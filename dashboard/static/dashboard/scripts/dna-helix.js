/**
 * OncoCare HIS — Custom Volumetric 3D DNA Helix Renderer
 * Built with Three.js | True transparent background
 * Replicates the rich, organic, glowing volumetric aesthetic of Spline 3D assets
 */
(function () {
    "use strict";

    var container = document.getElementById("dnaCanvas");
    if (!container) return;

    // ─── CONFIGURATION (Volumetric & Dense) ───────────────────
    var CFG = {
        helixRadius: 1.8,
        height: 17,
        turns: 3.5,
        basePairs: 38,
        strandPoints: 350,
        tubeRadius: 0.22,       // Thick organic main strands
        innerCoreRadius: 0.08,  // Glowing inner energy core
        sphereRadius: 0.28,     // Large glassy joint spheres
        pairRadius: 0.11,       // Thick volumetric base pair rungs
        particleCount: 320,     // Ambient glowing molecular dust
        rotationSpeed: 0.003,
        bobSpeed: 0.0008,
        bobAmplitude: 0.18
    };

    // ─── VIBRANT GLOW COLOR PALETTE ──────────────────────────
    var C = {
        strand1:      0x00d2d3,  // Electric Cyan
        strand1Emis:  0x0099aa,  // Cyan emissive
        strand2:      0x9b59b6,  // Glowing Violet/Magenta
        strand2Emis:  0x8e44ad,  // Violet emissive
        core1:        0xffffff,  // White hot core
        core2:        0xff79f0,  // Hot pink core
        pairLeft:     0x00e5e6,  // Bright Cyan half
        pairRight:    0xe056fd,  // Neon Magenta half
        nodeLeft:     0x00ffff,  // Cyan joint
        nodeRight:    0xff00ff,  // Magenta joint
        particle1:    0x00d2d3,  // Cyan dust
        particle2:    0xe056fd,  // Magenta dust
        lightCyan:    0x00d2d3,
        lightMagenta: 0xe056fd,
        lightGold:    0xffbe76
    };

    // ─── SCENE SETUP ─────────────────────────────────────────
    var scene = new THREE.Scene();

    var camera = new THREE.PerspectiveCamera(
        48,
        container.clientWidth / container.clientHeight,
        0.1,
        100
    );
    camera.position.set(0, 0, 13);
    camera.lookAt(0, 0, 0);

    var renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        premultipliedAlpha: false
    });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setClearColor(0x000000, 0);
    container.appendChild(renderer.domElement);

    // ─── LIGHTING SETUP (Rich & Cinematic) ────────────────────
    var ambientLight = new THREE.AmbientLight(0xffffff, 0.45);
    scene.add(ambientLight);

    var keyLight = new THREE.DirectionalLight(0xffffff, 0.85);
    keyLight.position.set(6, 10, 8);
    scene.add(keyLight);

    var cyanLight = new THREE.PointLight(C.lightCyan, 2.5, 25);
    cyanLight.position.set(4, 4, 5);
    scene.add(cyanLight);

    var magentaLight = new THREE.PointLight(C.lightMagenta, 2.8, 25);
    magentaLight.position.set(-4, -4, 5);
    scene.add(magentaLight);

    var goldRimLight = new THREE.PointLight(C.lightGold, 1.2, 20);
    goldRimLight.position.set(0, -6, -6);
    scene.add(goldRimLight);

    // ─── DNA GROUP ───────────────────────────────────────────
    var dnaGroup = new THREE.Group();
    scene.add(dnaGroup);

    // ─── HELIX CURVE GENERATION ──────────────────────────────
    function generateHelixPoints(phaseOffset) {
        var points = [];
        for (var i = 0; i <= CFG.strandPoints; i++) {
            var t = i / CFG.strandPoints;
            var angle = t * CFG.turns * Math.PI * 2 + phaseOffset;
            var x = CFG.helixRadius * Math.cos(angle);
            var z = CFG.helixRadius * Math.sin(angle);
            var y = t * CFG.height - CFG.height / 2;
            points.push(new THREE.Vector3(x, y, z));
        }
        return points;
    }

    var points1 = generateHelixPoints(0);
    var points2 = generateHelixPoints(Math.PI);

    var curve1 = new THREE.CatmullRomCurve3(points1);
    var curve2 = new THREE.CatmullRomCurve3(points2);

    // ─── MATERIALS (PBR Standard with Emissive Glow & Specular) ─
    var strandMat1 = new THREE.MeshStandardMaterial({
        color: C.strand1,
        emissive: C.strand1Emis,
        emissiveIntensity: 0.45,
        roughness: 0.18,
        metalness: 0.35,
        transparent: true,
        opacity: 0.94
    });

    var strandMat2 = new THREE.MeshStandardMaterial({
        color: C.strand2,
        emissive: C.strand2Emis,
        emissiveIntensity: 0.45,
        roughness: 0.18,
        metalness: 0.35,
        transparent: true,
        opacity: 0.94
    });

    var coreMat = new THREE.MeshBasicMaterial({
        color: 0xffffff,
        transparent: true,
        opacity: 0.85
    });

    // ─── BUILD MAIN STRAND TUBES ─────────────────────────────
    var tubeGeo1 = new THREE.TubeGeometry(curve1, CFG.strandPoints, CFG.tubeRadius, 16, false);
    var tubeGeo2 = new THREE.TubeGeometry(curve2, CFG.strandPoints, CFG.tubeRadius, 16, false);

    var strand1 = new THREE.Mesh(tubeGeo1, strandMat1);
    var strand2 = new THREE.Mesh(tubeGeo2, strandMat2);
    dnaGroup.add(strand1);
    dnaGroup.add(strand2);

    // Inner Glowing Energy Cores inside the strands
    var coreGeo1 = new THREE.TubeGeometry(curve1, CFG.strandPoints, CFG.innerCoreRadius, 8, false);
    var coreGeo2 = new THREE.TubeGeometry(curve2, CFG.strandPoints, CFG.innerCoreRadius, 8, false);
    dnaGroup.add(new THREE.Mesh(coreGeo1, coreMat));
    dnaGroup.add(new THREE.Mesh(coreGeo2, coreMat));

    // ─── SPHERICAL JOINT NODES ────────────────────────────────
    var sphereGeo = new THREE.SphereGeometry(CFG.sphereRadius, 18, 18);

    var nodeMat1 = new THREE.MeshStandardMaterial({
        color: 0xffffff,
        emissive: C.nodeLeft,
        emissiveIntensity: 0.65,
        roughness: 0.1,
        metalness: 0.5
    });

    var nodeMat2 = new THREE.MeshStandardMaterial({
        color: 0xffffff,
        emissive: C.nodeRight,
        emissiveIntensity: 0.65,
        roughness: 0.1,
        metalness: 0.5
    });

    // ─── BASE PAIRS (Split Dual-Tone Cylinders) ───────────────
    var pairMatLeft = new THREE.MeshStandardMaterial({
        color: C.pairLeft,
        emissive: C.pairLeft,
        emissiveIntensity: 0.4,
        roughness: 0.2,
        metalness: 0.3
    });

    var pairMatRight = new THREE.MeshStandardMaterial({
        color: C.pairRight,
        emissive: C.pairRight,
        emissiveIntensity: 0.4,
        roughness: 0.2,
        metalness: 0.3
    });

    for (var i = 0; i < CFG.basePairs; i++) {
        var t = i / CFG.basePairs;
        var p1 = curve1.getPointAt(t);
        var p2 = curve2.getPointAt(t);

        // Joint Spheres
        var s1 = new THREE.Mesh(sphereGeo, nodeMat1);
        s1.position.copy(p1);
        dnaGroup.add(s1);

        var s2 = new THREE.Mesh(sphereGeo, nodeMat2);
        s2.position.copy(p2);
        dnaGroup.add(s2);

        // Half Rung Left (Cyan)
        var mid = new THREE.Vector3().addVectors(p1, p2).multiplyScalar(0.5);
        var dir = new THREE.Vector3().subVectors(p2, p1);
        var fullLen = dir.length();
        var halfLen = fullLen * 0.48;

        var halfDir = dir.clone().normalize();

        var leftGeo = new THREE.CylinderGeometry(CFG.pairRadius, CFG.pairRadius, halfLen, 12, 1);
        var leftMesh = new THREE.Mesh(leftGeo, pairMatLeft);
        var leftCenter = new THREE.Vector3().addVectors(p1, mid).multiplyScalar(0.5);
        leftMesh.position.copy(leftCenter);
        leftMesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), halfDir);
        dnaGroup.add(leftMesh);

        // Half Rung Right (Magenta)
        var rightGeo = new THREE.CylinderGeometry(CFG.pairRadius, CFG.pairRadius, halfLen, 12, 1);
        var rightMesh = new THREE.Mesh(rightGeo, pairMatRight);
        var rightCenter = new THREE.Vector3().addVectors(mid, p2).multiplyScalar(0.5);
        rightMesh.position.copy(rightCenter);
        rightMesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), halfDir);
        dnaGroup.add(rightMesh);

        // Small glowing center junction sphere
        var centerSphere = new THREE.Mesh(
            new THREE.SphereGeometry(CFG.pairRadius * 1.3, 10, 10),
            coreMat
        );
        centerSphere.position.copy(mid);
        dnaGroup.add(centerSphere);
    }

    // ─── FLOATING MOLECULAR DUST DENSE PARTICLES ─────────────
    var particlePositions = new Float32Array(CFG.particleCount * 3);
    var particleColors = new Float32Array(CFG.particleCount * 3);

    var colorCyan = new THREE.Color(C.particle1);
    var colorMagenta = new THREE.Color(C.particle2);

    for (var i = 0; i < CFG.particleCount; i++) {
        particlePositions[i * 3]     = (Math.random() - 0.5) * 12;
        particlePositions[i * 3 + 1] = (Math.random() - 0.5) * 20;
        particlePositions[i * 3 + 2] = (Math.random() - 0.5) * 12;

        var chosenColor = Math.random() > 0.5 ? colorCyan : colorMagenta;
        particleColors[i * 3]     = chosenColor.r;
        particleColors[i * 3 + 1] = chosenColor.g;
        particleColors[i * 3 + 2] = chosenColor.b;
    }

    var particleGeo = new THREE.BufferGeometry();
    particleGeo.setAttribute("position", new THREE.BufferAttribute(particlePositions, 3));
    particleGeo.setAttribute("color", new THREE.BufferAttribute(particleColors, 3));

    // Particle sprite
    var pCanvas = document.createElement("canvas");
    pCanvas.width = 64;
    pCanvas.height = 64;
    var pCtx = pCanvas.getContext("2d");
    var grad = pCtx.createRadialGradient(32, 32, 0, 32, 32, 32);
    grad.addColorStop(0, "rgba(255, 255, 255, 1)");
    grad.addColorStop(0.3, "rgba(255, 255, 255, 0.8)");
    grad.addColorStop(0.6, "rgba(0, 210, 211, 0.3)");
    grad.addColorStop(1, "rgba(0, 0, 0, 0)");
    pCtx.fillStyle = grad;
    pCtx.fillRect(0, 0, 64, 64);

    var particleTexture = new THREE.CanvasTexture(pCanvas);

    var particleMat = new THREE.PointsMaterial({
        map: particleTexture,
        size: 0.32,
        vertexColors: true,
        transparent: true,
        opacity: 0.75,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        sizeAttenuation: true
    });

    var particles = new THREE.Points(particleGeo, particleMat);
    dnaGroup.add(particles);

    // ─── INTERACTION HANDLERS (Drag & Hover Parallax) ─────────
    var mouseX = 0, mouseY = 0;
    var targetRotX = 0, targetRotY = 0;
    var isDragging = false;
    var prevMouseX = 0, prevMouseY = 0;
    var dragRotX = 0, dragRotY = 0;

    container.addEventListener("mousedown", function (e) {
        isDragging = true;
        prevMouseX = e.clientX;
        prevMouseY = e.clientY;
        container.style.cursor = "grabbing";
    });

    window.addEventListener("mousemove", function (e) {
        if (isDragging) {
            var dx = e.clientX - prevMouseX;
            var dy = e.clientY - prevMouseY;
            dragRotY += dx * 0.005;
            dragRotX += dy * 0.005;
            prevMouseX = e.clientX;
            prevMouseY = e.clientY;
        }
        var rect = container.getBoundingClientRect();
        mouseX = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
        mouseY = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
    });

    window.addEventListener("mouseup", function () {
        isDragging = false;
        container.style.cursor = "grab";
    });

    // Touch support
    container.addEventListener("touchstart", function (e) {
        isDragging = true;
        prevMouseX = e.touches[0].clientX;
        prevMouseY = e.touches[0].clientY;
    }, { passive: true });

    container.addEventListener("touchmove", function (e) {
        if (isDragging && e.touches.length === 1) {
            var dx = e.touches[0].clientX - prevMouseX;
            var dy = e.touches[0].clientY - prevMouseY;
            dragRotY += dx * 0.005;
            dragRotX += dy * 0.005;
            prevMouseX = e.touches[0].clientX;
            prevMouseY = e.touches[0].clientY;
        }
    }, { passive: true });

    container.addEventListener("touchend", function () {
        isDragging = false;
    });

    // ─── RESIZE HANDLER ──────────────────────────────────────
    function onResize() {
        var w = container.clientWidth;
        var h = container.clientHeight;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
    }
    window.addEventListener("resize", onResize);

    // ─── ANIMATION LOOP ─────────────────────────────────────
    var clock = new THREE.Clock();

    function animate() {
        requestAnimationFrame(animate);

        var elapsed = clock.getElapsedTime();

        // Smooth Auto-rotation
        dnaGroup.rotation.y += CFG.rotationSpeed;

        // Gentle floating bob
        dnaGroup.position.y = Math.sin(elapsed * 1.2) * CFG.bobAmplitude;

        // Apply mouse drag smoothing
        targetRotX += (dragRotX - targetRotX) * 0.08;
        targetRotY += (dragRotY - targetRotY) * 0.08;

        dnaGroup.rotation.x = targetRotX + mouseY * 0.06;
        dnaGroup.rotation.y += targetRotY * 0.01;

        // Orbiting lights for dynamic specular highlights
        cyanLight.position.x = Math.sin(elapsed * 0.8) * 6;
        cyanLight.position.z = Math.cos(elapsed * 0.8) * 6;

        magentaLight.position.x = -Math.sin(elapsed * 0.8) * 6;
        magentaLight.position.z = -Math.cos(elapsed * 0.8) * 6;

        // Animate particles
        var positions = particles.geometry.attributes.position.array;
        for (var i = 0; i < CFG.particleCount; i++) {
            positions[i * 3 + 1] += Math.sin(elapsed + i) * 0.003;
            if (positions[i * 3 + 1] > 10) positions[i * 3 + 1] = -10;
            if (positions[i * 3 + 1] < -10) positions[i * 3 + 1] = 10;
        }
        particles.geometry.attributes.position.needsUpdate = true;

        renderer.render(scene, camera);
    }

    // Initial tilt angle
    dnaGroup.rotation.x = 0.2;
    dnaGroup.rotation.z = 0.12;

    animate();

    // Signal loader done
    container.classList.add("dna-loaded");
    var loader = document.getElementById("splineLoader");
    if (loader) loader.classList.add("loaded");
})();
