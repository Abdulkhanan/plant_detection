document.addEventListener("DOMContentLoaded", () => {
    const buttons = document.querySelectorAll(".btn-learn");
    const container = document.querySelector(".materi-container");
    const contentDiv = document.getElementById("materi-content");

    buttons.forEach(btn => {
        btn.addEventListener("click", async () => {
            const materiName = btn.dataset.materi;

            try {
                const response = await fetch("/static/data/materi.json");
                const data = await response.json();
                const materi = data.materi.find(m => m.id === materiName);

                if (!materi) {
                    console.warn("Materi tidak ditemukan:", materiName);
                    return;
                }

                container.style.display = "none";

                let isiHTML = `<div class="materi-detail animate-fade">
                                    <h3>${materi.judul}</h3>`;

                // ======= Gambar utama =======
                if (Array.isArray(materi.gambar)) {
                    isiHTML += `<div class="gambar-container">`;
                    materi.gambar.forEach((imgSrc, idx) => {
                        isiHTML += `<img src="${imgSrc}" alt="${materi.judul} ${idx + 1}" class="materi-img gambar-materi multiple" />`;
                    });
                    isiHTML += `</div>`;
                } else if (materi.gambar) {
                    isiHTML += `<div class="gambar-container">
                                    <img src="${materi.gambar}" alt="${materi.judul}" class="materi-img gambar-materi single" />
                                </div>`;
                }

                // ======= Submateri =======
                if (materi.submateri && materi.submateri.length > 0) {
                    materi.submateri.forEach((sub, i) => {
                        isiHTML += `<div class="submateri">
                                        <h4>${i + 1}. ${sub.judul}</h4>`;

                        // 🔸 Gambar submateri (diperbaiki)
                        if (Array.isArray(sub.gambar)) {
                            isiHTML += `<div class="gambar-container">`;
                            sub.gambar.forEach((imgSrc, idx) => {
                                isiHTML += `<img src="${imgSrc}" alt="${sub.judul} ${idx + 1}" class="submateri-img gambar-materi multiple" />`;
                            });
                            isiHTML += `</div>`;
                        } else if (sub.gambar) {
                            isiHTML += `<div class="gambar-container">
                                            <img src="${sub.gambar}" alt="${sub.judul}" class="submateri-img gambar-materi single" />
                                        </div>`;
                        }

                        // 🔸 Isi teks submateri
                        if (sub.isi) {
                            const isiParagraf = sub.isi
                                .split("\n")
                                .map(p => p.trim() ? `<p class="isi-paragraf">${p.trim()}</p>` : "")
                                .join("");
                            isiHTML += isiParagraf;
                        }

                        // 🔸 Mekanisme (list)
                        if (sub.mekanisme && Array.isArray(sub.mekanisme) && sub.mekanisme.length > 0) {
                            const header = sub.mekanisme[0];
                            const listItems = sub.mekanisme.slice(1);
                            isiHTML += `<div class="mekanisme-list-container">
                                            <h5>${header}</h5>
                                            <ol class="mekanisme-ol">`;
                            listItems.forEach(item => {
                                isiHTML += `<li>${item}</li>`;
                            });
                            isiHTML += `</ol></div>`;
                        }

                        // 🔸 Referensi
                        if (sub.referensi && Array.isArray(sub.referensi) && sub.referensi.length > 0) {
                            isiHTML += `<div class="referensi-container">
                                            <h4>📚 Sumber Referensi Akademik (Google Scholar)</h4>
                                            <p>Perdalam pemahaman Anda dengan membaca artikel ilmiah terkait:</p>
                                            <ul>`;
                            sub.referensi.forEach(ref => {
                                isiHTML += `<li><a href="${ref.url}" target="_blank" class="scholar-link">${ref.judul}</a></li>`;
                            });
                            isiHTML += `</ul></div>`;
                        }
                        if(sub.video_youtube){
                            sub.video_youtube.forEach(v => {
                             isiHTML += `<div class="video-container">
                                            <h5>${v.judul}</h5>
                                            <iframe width="560" height="315" src="${v.url.replace("watch?v=", "embed/")}" frameborder="0" allowfullscreen></iframe>
                                        </div>`;
                                                });
                                            }


                        isiHTML += `</div>`;
                    });
                } else if (materi.isi) {
                    const isiParagraf = materi.isi
                        .split("\n")
                        .map(p => p.trim() ? `<p class="isi-paragraf">${p.trim()}</p>` : "")
                        .join("");
                    isiHTML += isiParagraf;
                }

                isiHTML += `<button id="btn-kembali" class="btn-back">← Kembali</button></div>`;

                contentDiv.innerHTML = isiHTML;
                contentDiv.style.display = "block";
                contentDiv.scrollIntoView({ behavior: "smooth" });

                document.getElementById("btn-kembali").addEventListener("click", () => {
                    contentDiv.style.display = "none";
                    contentDiv.innerHTML = "";
                    container.style.display = "flex";
                });

            } catch (error) {
                console.error("Gagal memuat materi:", error);
            }
        });
    });
});
