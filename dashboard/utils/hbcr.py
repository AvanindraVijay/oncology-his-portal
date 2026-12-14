from django.db import transaction
from django.utils import timezone


def generate_hbcr_no() -> str:
    """
    Return the next Patient Registry Number for the current year.
    Must be called INSIDE a view or atomic block; wraps its own transaction.
    """
    # Import here to avoid circular imports — adjust the path to your model
    from core_from.models import PatientCoreForm          # ← update if model lives elsewhere

    current_year = timezone.now().year
    yy = str(current_year)[-2:]                   # e.g. "26"

    with transaction.atomic():
        # Lock all rows for this year to prevent race conditions
        last = (
            PatientCoreForm.objects
            .filter(hbcr_no__startswith=yy + "-")
            .select_for_update()
            .order_by("-hbcr_no")
            .first()
        )

        if last and last.hbcr_no:
            try:
                seq = int(last.hbcr_no.split("-")[1]) + 1
            except (IndexError, ValueError):
                seq = 1
        else:
            seq = 1                               # First form of the year

        return f"{yy}-{seq:05d}"                  # e.g. "26-00001"


# ============================================================
# In your VIEW (dashboard/views.py or wherever core_form lives)
# ============================================================
"""
STEP 1 — GET request: generate and pass the HBCR number to the template.

from dashboard.utils.hbcr import generate_hbcr_no

def core_form_view(request):
    if request.method == "GET":
        context = {
            # ... all your existing context vars ...
            "hbcr_no": generate_hbcr_no(),   # ← add this
        }
        return render(request, "dashboard/core_form.html", context)

    if request.method == "POST":
        hbcr_no = request.POST.get("hbcr_no", "").strip()

        # Basic server-side format guard
        import re
        if not re.match(r"^\d{2}-\d{5}$", hbcr_no):
            # Reject or regenerate — your choice
            return HttpResponseBadRequest("Invalid HBCR number.")

        # Save to your model as usual
        form = CoreForm(hbcr_no=hbcr_no, ...)
        form.save()
        ...


STEP 2 — In core_form.html, change the HBCR input to:

    <input
        type="text"
        class="form-control bg-light"
        name="hbcr_no"
        value="{{ hbcr_no }}"       ← pre-filled by view
        readonly                     ← user cannot edit
        required>

    (Remove the placeholder= since the value is always present.)


STEP 3 — Remove applyHBCRMask() from core_form_script.js entirely.
         The field is readonly — no mask needed.
         The blur validation is also unnecessary since the value is server-set.

         The only JS you need is the inline guard below (see hbcr_field_patch.js).
"""