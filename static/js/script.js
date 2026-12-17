
// 1. Smooth reveal animation
const sections = document.querySelectorAll("section");

const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
        if (entry.isIntersecting) {
            entry.target.classList.add("show");
        }
    });
}, {
    threshold: 0.12
});

sections.forEach((section) => {
    section.classList.add("reveal");
    observer.observe(section);
});


// 2. Join button interaction
const joinButtons = document.querySelectorAll(
    ".nav-btn, .primary-btn"
);

joinButtons.forEach((button) => {
    button.addEventListener("click", () => {
        console.log("Welcome to Liya Gym!");
    });
});


// 3. Navigation active link
const navLinks = document.querySelectorAll(".nav-links a");

navLinks.forEach((link) => {
    link.addEventListener("click", () => {
        navLinks.forEach((item) => {
            item.classList.remove("active");
        });

        link.classList.add("active");
    });
});

// OPEN MEMBERSHIP POPUP

const popup = document.getElementById("enquiryPopup");

const closeButton = document.getElementById("closePopup");

const openButtons = document.querySelectorAll(
    "header .nav-btn, .hero-buttons .primary-btn, .journey > .primary-btn"
);

openButtons.forEach((button) => {
    button.addEventListener("click", (event) => {
        event.preventDefault();
        popup.classList.add("active");
    });
});


// CLOSE POPUP

closeButton.addEventListener("click", () => {
    popup.classList.remove("active");
});


// CLOSE WHEN CLICKING OUTSIDE

popup.addEventListener("click", (event) => {
    if (event.target === popup) {
        popup.classList.remove("active");
    }
});


// CLOSE USING ESCAPE KEY

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
        popup.classList.remove("active");
    }
});


// FORM SUBMISSION

const enquiryForm = document.getElementById("enquiryForm");

enquiryForm.addEventListener("submit", async (event) => {
    event.preventDefault();
event.stopImmediatePropagation();

console.log("SUBMIT FIRED");
console.log("Default prevented:", event.defaultPrevented);

    const formData = {
        name: document.getElementById("name").value,
        phone: document.getElementById("phone").value,
        goal: document.getElementById("goal").value,
        membership: document.getElementById("membership").value
    };

    try {
        const response = await fetch("https://liya-gym-website.onrender.com/api/enquiry", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(formData)
        });

        const result = await response.json();

        if (response.ok) {
            alert(result.message);
            enquiryForm.reset();
            popup.classList.remove("active");
        } else {
            alert(result.error || "Something went wrong.");
        }

    } catch (error) {
        alert("Backend connection failed. Please try again.");
        console.error(error);
    }
});


const menuToggle = document.getElementById("menuToggle");
const mobileNavLinks = document.getElementById("navLinks");

menuToggle.addEventListener("click", () => {
    mobileNavLinks.classList.toggle("active");

    menuToggle.textContent =
        mobileNavLinks.classList.contains("active") ? "✕" : "☰";
});

mobileNavLinks.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
        mobileNavLinks.classList.remove("active");
        menuToggle.textContent = "☰";
    });
});
const backToTop = document.getElementById("backToTop");

backToTop.addEventListener("click", function () {
    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
});
window.addEventListener("scroll", function () {
    if (window.scrollY > 300) {
        backToTop.style.display = "block";
    } else {
        backToTop.style.display = "none";
    }
});