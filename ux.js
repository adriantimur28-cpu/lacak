// Peningkatan UX umum: pesan, tombol loading, tampil/sembunyi sandi, isi otomatis, salin.
(function () {
  // pesan: tombol tutup + hilang otomatis (pesan sukses saja)
  document.querySelectorAll(".pesan").forEach(function (p) {
    function tutup() { p.classList.add("pudar"); setTimeout(function () { p.remove(); }, 300); }
    p.querySelector(".pesan-tutup").addEventListener("click", tutup);
    if (p.hasAttribute("data-hilang")) setTimeout(tutup, 6000);
  });

  // tombol simpan: nonaktif + teks "Memproses..." agar tidak terkirim dua kali
  document.querySelectorAll("form").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      if (e.defaultPrevented) return;
      var b = f.querySelector("button:not([type]), button[type=submit]");
      if (!b || b.disabled) return;
      setTimeout(function () { b.dataset.asli = b.textContent; b.textContent = "Memproses…"; b.disabled = true; b.classList.add("memuat"); }, 0);
    });
  });
  // kembali dari tombol Back peramban: aktifkan lagi tombolnya
  window.addEventListener("pageshow", function () {
    document.querySelectorAll("button.memuat").forEach(function (b) { b.disabled = false; b.textContent = b.dataset.asli; b.classList.remove("memuat"); });
  });

  // lihat / sembunyikan kata sandi
  document.querySelectorAll("[data-lihat-sandi]").forEach(function (b) {
    b.addEventListener("click", function () {
      var i = document.querySelector(b.dataset.lihatSandi), t = i.type === "password";
      i.type = t ? "text" : "password"; b.textContent = t ? "Sembunyi" : "Lihat";
      b.setAttribute("aria-label", t ? "Sembunyikan kata sandi" : "Tampilkan kata sandi");
    });
  });

  // akun demo
  document.querySelectorAll("[data-isi]").forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.dataset.isi.split("|");
      document.getElementById("hp").value = v[0]; document.getElementById("pw").value = v[1];
      document.getElementById("pw").focus();
    });
  });

  // salin resi / tautan
  function salin(teks, tombol) {
    var asli = tombol.textContent;
    function ok() { tombol.textContent = "Tersalin ✓"; setTimeout(function () { tombol.textContent = asli; }, 1600); }
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(teks).then(ok); return; }
    var t = document.createElement("textarea"); t.value = teks; document.body.appendChild(t); t.select();
    try { document.execCommand("copy"); ok(); } catch (e) {} t.remove();
  }
  document.querySelectorAll("[data-salin]").forEach(function (b) { b.addEventListener("click", function () { salin(b.dataset.salin, b); }); });
  document.querySelectorAll("[data-salin-url]").forEach(function (b) {
    b.addEventListener("click", function () {
      var r = (document.getElementById("resi") || {}).value || "";
      salin(location.origin + "/lacak?resi=" + encodeURIComponent(r.trim().toUpperCase()), b);
    });
  });
})();
