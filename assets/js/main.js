// Tavenrox site scripts — inquiry goes straight to WhatsApp / email, no backend needed (GitHub Pages).
var WA_NUMBER = "8615811854803";
var EMAIL = "jaxmo@tavenrox.com";

document.addEventListener("DOMContentLoaded", function () {
  var burger = document.querySelector(".burger");
  var menu = document.querySelector(".menu");
  if (burger && menu) burger.addEventListener("click", function () { menu.classList.toggle("open"); });

  var year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();

  // Pre-fill machine field from ?machine= links on product pages
  var params = new URLSearchParams(window.location.search);
  var machine = params.get("machine");
  var machineField = document.getElementById("machine");
  if (machine && machineField) machineField.value = machine;

  function inquiryText() {
    function v(id) { var el = document.getElementById(id); return el ? el.value.trim() : ""; }
    var lines = [
      "Hello Tavenrox, I would like a quotation.",
      "Machine: " + (v("machine") || "-"),
      "Product / material: " + (v("material") || "-"),
      "Bottle / container: " + (v("bottle") || "-"),
      "Filling volume: " + (v("volume") || "-"),
      "Target capacity: " + (v("capacity") || "-"),
      "Cap type / line needs: " + (v("capline") || "-"),
      "Destination country: " + (v("country") || "-"),
      "Name: " + (v("name") || "-"),
      "Contact: " + (v("contact") || "-"),
      v("message") ? "Message: " + v("message") : ""
    ].filter(Boolean);
    return lines.join("\n");
  }

  var waBtn = document.getElementById("send-whatsapp");
  if (waBtn) waBtn.addEventListener("click", function () {
    window.open("https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(inquiryText()), "_blank");
  });
  var mailBtn = document.getElementById("send-email");
  if (mailBtn) mailBtn.addEventListener("click", function () {
    window.location.href = "mailto:" + EMAIL + "?subject=" +
      encodeURIComponent("Quotation request — Tavenrox packaging machinery") +
      "&body=" + encodeURIComponent(inquiryText());
  });
});

// Hero poster carousel: auto-play, arrows, dots, pause on hover/touch
(function () {
  var car = document.querySelector('.carousel');
  if (!car) return;
  var track = car.querySelector('.carousel-track');
  var slides = car.querySelectorAll('.carousel-slide');
  var dotsBox = car.querySelector('.carousel-dots');
  var i = 0, timer = null;
  slides.forEach(function (_, n) {
    var d = document.createElement('button');
    d.className = 'carousel-dot' + (n === 0 ? ' active' : '');
    d.setAttribute('aria-label', 'Show image ' + (n + 1));
    d.addEventListener('click', function () { go(n); restart(); });
    dotsBox.appendChild(d);
  });
  var dots = dotsBox.children;
  function go(n) {
    i = (n + slides.length) % slides.length;
    track.style.transform = 'translateX(-' + i * 100 + '%)';
    for (var k = 0; k < dots.length; k++) dots[k].classList.toggle('active', k === i);
  }
  function restart() { clearInterval(timer); timer = setInterval(function () { go(i + 1); }, 4000); }
  car.querySelector('.carousel-prev').addEventListener('click', function () { go(i - 1); restart(); });
  car.querySelector('.carousel-next').addEventListener('click', function () { go(i + 1); restart(); });
  car.addEventListener('mouseenter', function () { clearInterval(timer); });
  car.addEventListener('mouseleave', restart);
  restart();
})();
