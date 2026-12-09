// Tampilkan jarak & estimasi langsung saat kota/layanan dipilih (perhitungan dari server).
(function () {
  var kotak = document.getElementById("estimasi");
  if (!kotak) return;
  var asal = document.getElementById("kota_asal");
  var tujuan = document.getElementById("kota_tujuan");
  var layanan = document.getElementById("layanan");

  function hitung() {
    if (!asal.value || !tujuan.value) {
      kotak.textContent = "Pilih kota asal dan tujuan untuk melihat jarak dan estimasi.";
      return;
    }
    var q = new URLSearchParams({
      asal: asal.value, tujuan: tujuan.value, layanan: layanan.value,
      dibuat: kotak.dataset.dibuat || ""
    });
    fetch(kotak.dataset.url + "?" + q.toString(), { credentials: "same-origin" })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        kotak.textContent = d.ok
          ? "Jarak ± " + d.jarak_km + " km  •  Estimasi " + d.hari + " hari  •  Tiba ± " + d.tiba
          : "Estimasi tidak tersedia.";
      })
      .catch(function () { kotak.textContent = "Gagal menghitung estimasi."; });
  }
  [asal, tujuan, layanan].forEach(function (el) { el.addEventListener("change", hitung); });
  hitung();
})();
