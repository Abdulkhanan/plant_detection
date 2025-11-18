// =============================================
// 1️⃣ NAVBAR — HAMBURGER TOGGLE + ANIMASI X
// =============================================
const menuToggle = document.querySelector(".menu-toggle");
const navLinks = document.querySelector(".nav-links");

if (menuToggle && navLinks) {

    // Klik hamburger
    menuToggle.addEventListener("click", (e) => {
        e.stopPropagation();

        navLinks.classList.toggle("show");
        menuToggle.classList.toggle("active");      // animasi jadi X
        document.body.classList.toggle("menu-open");
    });

    // Klik di luar menu → tutup
    document.addEventListener("click", (e) => {
        if (
            !navLinks.contains(e.target) &&
            !menuToggle.contains(e.target) &&
            navLinks.classList.contains("show")
        ) {
            navLinks.classList.remove("show");
            menuToggle.classList.remove("active");
            document.body.classList.remove("menu-open");
        }
    });

    // Klik salah satu link → tutup juga
    document.querySelectorAll(".nav-links a").forEach((el) => {
        el.addEventListener("click", () => {
            navLinks.classList.remove("show");
            menuToggle.classList.remove("active");
            document.body.classList.remove("menu-open");
        });
    });
}

// ===============================
// PREVIEW GAMBAR
// ===============================
const inputImage = document.getElementById("inputImage");
const previewImage = document.getElementById("previewImage");

if (inputImage) {
    inputImage.addEventListener("change", function () {
        const file = this.files[0];
        if (file) {
            previewImage.src = URL.createObjectURL(file);
            previewImage.classList.remove("d-none");
        }
    });
}


// ===============================
// PROSES DETEKSI /predict
// ===============================
const detectBtn = document.getElementById("detect-btn");
const resetBtn = document.getElementById("reset-btn");

const loadingBox = document.getElementById("loading");
const errorBox = document.getElementById("error-section");
const resultBox = document.getElementById("result-section");

if (detectBtn) {
    detectBtn.addEventListener("click", async () => {
        const file = inputImage.files[0];

        if (!file) {
            errorBox.classList.remove("d-none");
            errorBox.innerText = "Silakan pilih gambar terlebih dahulu.";
            return;
        }

        errorBox.classList.add("d-none");
        resultBox.classList.add("d-none");
        loadingBox.classList.remove("d-none");

        const formData = new FormData();
        formData.append("file", file);

        try {
            const response = await fetch("/predict", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            loadingBox.classList.add("d-none");
            resultBox.classList.remove("d-none");

            document.getElementById("disease-name").innerHTML = result.penyakit;
            document.getElementById("confidence").innerText = result.confidence;
            document.getElementById("disease-desc").innerHTML = result.deskripsi;
            document.getElementById("disease-solution").innerHTML = result.solusi;

        } catch (err) {
            loadingBox.classList.add("d-none");
            errorBox.classList.remove("d-none");
            errorBox.innerText = "Terjadi kesalahan dalam menghubungi server.";
        }
    });
}


// ===============================
// RESET
// ===============================
if (resetBtn) {
    resetBtn.addEventListener("click", () => {
        inputImage.value = "";
        previewImage.classList.add("d-none");
        resultBox.classList.add("d-none");
        errorBox.classList.add("d-none");
    });
}

