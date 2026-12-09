// Form pembaruan status: bukti hanya untuk "Terkirim", saran lokasi, pratinjau foto, konfirmasi.
(function () {
  var form = document.querySelector("form");
  var bukti = document.getElementById("bukti");
  if (!form || !bukti) return;
  var radios = form.querySelectorAll("input[name=status]");
  function terpilih() { var r = form.querySelector("input[name=status]:checked"); return r ? r.value : ""; }
  function atur() { bukti.hidden = terpilih() !== "Terkirim"; }
  radios.forEach(function (r) { r.addEventListener("change", atur); });
  atur();

  var lokasi = document.getElementById("lokasi");
  document.querySelectorAll("[data-lokasi]").forEach(function (b) {
    b.addEventListener("click", function () { lokasi.value = b.dataset.lokasi; lokasi.focus(); });
  });

  var foto = document.getElementById("foto"), pra = document.getElementById("pratinjau");
  if (foto) foto.addEventListener("change", function () {
    var f = foto.files && foto.files[0];
    if (!f) { pra.hidden = true; return; }
    pra.src = URL.createObjectURL(f); pra.hidden = false;
  });

  form.addEventListener("submit", function (e) {
    if (terpilih() === "Terkirim" && !confirm("Tandai paket sebagai TERKIRIM? Status ini tidak dapat diubah lagi.")) {
      e.preventDefault();
    }
  });
})();
