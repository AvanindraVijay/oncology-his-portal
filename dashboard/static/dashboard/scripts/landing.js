document.addEventListener("DOMContentLoaded", function () {
    // 1. GSAP HERO ENTRANCE ANIMATION (Staggered)
    if (typeof gsap !== "undefined") {
        gsap.from(".animate-up", {
            y: 40,
            opacity: 0,
            duration: 0.9,
            stagger: 0.12,
            ease: "power3.out",
            delay: 0.1
        });

        gsap.from(".animate-fade", {
            opacity: 0,
            scale: 0.95,
            duration: 1.2,
            delay: 0.3,
            ease: "power2.out"
        });
    }

    // 2. INTERSECTION OBSERVER FOR SCROLL REVEAL (Sequential Reveal)
    var scrollObserver = new IntersectionObserver(function (entries, observer) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                if (typeof gsap !== "undefined") {
                    gsap.to(entry.target, {
                        y: 0,
                        opacity: 1,
                        duration: 0.8,
                        ease: "power3.out"
                    });
                } else {
                    entry.target.style.opacity = "1";
                    entry.target.style.transform = "translateY(0)";
                }
                observer.unobserve(entry.target);
            }
        });
    }, { root: null, rootMargin: "0px", threshold: 0.15 });

    document.querySelectorAll(".animate-card").forEach(function (card) {
        if (typeof gsap !== "undefined") {
            gsap.set(card, { y: 50, opacity: 0 });
        }
        scrollObserver.observe(card);
    });
});
