import json
import re
import subprocess
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from master.models import ChemoLoadProtocol


class Command(BaseCommand):
    help = "Import chemo load protocols from a JavaScript file containing const PROTOCOLS = [...]."

    def add_arguments(self, parser):
        parser.add_argument("path", help="Path to the JS/text file that contains the PROTOCOLS array.")

    def handle(self, *args, **options):
        source = Path(options["path"])
        if not source.exists():
            raise CommandError(f"File not found: {source}")

        protocols = self._load_protocols_with_node(source)
        created = 0
        updated = 0

        for index, protocol in enumerate(protocols, start=1):
            label = (protocol.get("name") or "").strip()
            tumour_label = (protocol.get("tumour") or "Unknown").strip()
            if not label:
                continue

            base_code = slugify(f"{tumour_label}-{label}") or f"protocol-{index}"
            code = base_code[:255]
            defaults = {
                "label": label,
                "tumour_label": tumour_label,
                "frequency": protocol.get("freq") or "",
                "pre_hydration": protocol.get("prehydr") or "",
                "post_hydration": protocol.get("posthydr") or "",
                "antiemetic_protocol": protocol.get("antiemetic") or "",
                "gcsf": protocol.get("gcsf") or "",
                "monitoring": protocol.get("monitoring") or "",
                "additional_nursing": protocol.get("additional_nursing") or "",
                "notes": protocol.get("notes") or "",
                "drug_schedule": self._normalize_drugs(protocol.get("drugs") or []),
            }
            _, was_created = ChemoLoadProtocol.objects.update_or_create(
                code=code,
                defaults=defaults,
            )
            created += int(was_created)
            updated += int(not was_created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Imported {created + updated} chemo load protocols "
                f"({created} created, {updated} updated)."
            )
        )

    def _load_protocols_with_node(self, source):
        script = r"""
const fs = require('fs');
const vm = require('vm');
const text = fs.readFileSync(process.argv[1], 'utf8');
const match = text.match(/const\s+PROTOCOLS\s*=\s*(\[[\s\S]*?\]);/);
if (!match) {
  throw new Error('Could not find const PROTOCOLS = [...] in the file.');
}
const context = {};
vm.createContext(context);
vm.runInContext('PROTOCOLS = ' + match[1], context);
process.stdout.write(JSON.stringify(context.PROTOCOLS));
"""
        try:
            result = subprocess.run(
                ["node", "-e", script, str(source)],
                check=True,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError as exc:
            raise CommandError("Node.js is required for importing JavaScript protocol files.") from exc
        except subprocess.CalledProcessError as exc:
            raise CommandError(exc.stderr.strip() or "Failed to parse protocol JavaScript.") from exc

        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise CommandError("Node.js did not return valid JSON.") from exc

    def _normalize_drugs(self, drugs):
        return [
            {
                "drug": drug.get("drug") or "",
                "dose": drug.get("dose") or "",
                "diluent": drug.get("diluent") or "",
                "route": drug.get("route") or "",
                "duration": drug.get("duration") or "",
            }
            for drug in drugs
        ]
