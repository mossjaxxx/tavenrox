// Tavenrox site scripts — inquiry goes straight to WhatsApp / email, no backend needed (GitHub Pages).
var WA_NUMBER = "8615811854803";
var EMAIL = "jaxmo@tavenrox.com";

// Remember landing page + UTM for inquiry attribution (session only, nothing stored server-side).
try {
  if (!sessionStorage.getItem("tvx_landing")) {
    sessionStorage.setItem("tvx_landing", window.location.pathname + window.location.search);
  }
} catch (e) {}

document.addEventListener("DOMContentLoaded", function () {
  var burger = document.querySelector(".burger");
  var menu = document.querySelector(".menu");
  if (burger && menu) burger.addEventListener("click", function () { menu.classList.toggle("open"); });

  var year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();

  var params = new URLSearchParams(window.location.search);
  function v(id) { var el = document.getElementById(id); return el ? el.value.trim() : ""; }
  function setVal(id, val) { var el = document.getElementById(id); if (el && val) el.value = val; }

  // Pre-select product category from ?product= (legacy ?machine= still supported)
  var productMap = {
    "filling": "Filling machine", "capping": "Capping machine",
    "labeling": "Labeling machine", "packaging-lines": "Complete packaging line",
    "accessories": "Line accessories", "other": "Other / not sure yet"
  };
  var product = params.get("product");
  if (product && productMap[product]) setVal("category", productMap[product]);
  if (params.get("machine")) setVal("machine", params.get("machine"));
  if (params.get("request") === "fat-video") {
    setVal("message", "Please send me a FAT test video for this machine / line.");
  } else if (params.get("request") === "spec-sheet") {
    setVal("message", "Please send me the spec sheet (PDF) for this machine / line.");
  }

  // Two-step RFQ form
  var step1 = document.getElementById("rfq-step-1");
  var step2 = document.getElementById("rfq-step-2");
  function showStep(n) {
    if (!step1 || !step2) return;
    step1.classList.toggle("active", n === 1);
    step2.classList.toggle("active", n === 2);
    var i1 = document.getElementById("step-ind-1"), i2 = document.getElementById("step-ind-2");
    if (i1) i1.classList.toggle("on", n === 1);
    if (i2) i2.classList.toggle("on", n === 2);
  }
  function mark(id, ok) {
    var el = document.getElementById(id);
    if (el && el.closest(".field")) el.closest(".field").classList.toggle("invalid", !ok);
    return ok;
  }
  function validStep1() {
    var email = v("work-email"), wa = v("whatsapp");
    var emailOk = !email || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    var waOk = !wa || wa.replace(/\D/g, "").length >= 7;
    var contactOk = (email && emailOk) || (wa && waOk);
    var ok = mark("name", !!v("name"));
    ok = mark("category", !!v("category")) && ok;
    mark("work-email", contactOk && emailOk);
    mark("whatsapp", contactOk && waOk);
    return ok && contactOk;
  }
  var nextBtn = document.getElementById("rfq-next");
  if (nextBtn) nextBtn.addEventListener("click", function () { if (validStep1()) showStep(2); });
  var backBtn = document.getElementById("rfq-back");
  if (backBtn) backBtn.addEventListener("click", function () { showStep(1); });

  function attribution() {
    var landing = "";
    try { landing = sessionStorage.getItem("tvx_landing") || ""; } catch (e) {}
    var src = params.get("source") || document.referrer || landing || window.location.pathname;
    var utm = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"]
      .filter(function (k) { return params.get(k); })
      .map(function (k) { return k + "=" + params.get(k); }).join("&");
    if (!utm && landing.indexOf("utm_") > -1) utm = landing.split("?")[1] || "";
    return "Source page: " + src + (utm ? "\nUTM: " + utm : "");
  }
  function inquiryText() {
    var lines = [
      "Hello Tavenrox, I would like a line proposal and quotation.",
      "Name / Company: " + (v("name") || "-"),
      "Work email: " + (v("work-email") || "-"),
      "WhatsApp: " + (v("whatsapp") || "-"),
      "Product category: " + (v("category") || "-"),
      v("machine") ? "Machine / line of interest: " + v("machine") : "",
      v("material") ? "Product / liquid type: " + v("material") : "",
      v("capacity") ? "Target output: " + v("capacity") : "",
      v("bottle") ? "Bottle material / size: " + v("bottle") : "",
      v("capline") ? "Cap type: " + v("capline") : "",
      v("country") ? "Country / voltage: " + v("country") : "",
      v("timeline") ? "Expected timeline: " + v("timeline") : "",
      v("message") ? "Message: " + v("message") : "",
      attribution()
    ].filter(Boolean);
    return lines.join("\n");
  }
  function isBot() { return !!v("company-website"); } // honeypot
  function finish() { setTimeout(function () { window.location.href = "thank-you.html"; }, 700); }

  var waBtn = document.getElementById("send-whatsapp");
  if (waBtn) waBtn.addEventListener("click", function () {
    if (!validStep1()) { showStep(1); return; }
    if (isBot()) { window.location.href = "thank-you.html"; return; }
    window.open("https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(inquiryText()), "_blank");
    finish();
  });
  var mailBtn = document.getElementById("send-email");
  if (mailBtn) mailBtn.addEventListener("click", function () {
    if (!validStep1()) { showStep(1); return; }
    if (isBot()) { window.location.href = "thank-you.html"; return; }
    var a = document.createElement("a");
    a.href = "mailto:" + EMAIL + "?subject=" +
      encodeURIComponent("Line proposal & quotation request — Tavenrox") +
      "&body=" + encodeURIComponent(inquiryText());
    document.body.appendChild(a); a.click(); a.remove();
    finish();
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

// Full-screen hero carousel: crossfade, arrows, dots, pause on hover
(function () {
  var hero = document.querySelector('.hero-full');
  if (!hero) return;
  var slides = hero.querySelectorAll('.slide');
  var dotsBox = hero.querySelector('.dots');
  var caption = hero.querySelector('.slide-caption');
  var i = 0, timer = null;
  slides.forEach(function (s, n) {
    var d = document.createElement('button');
    d.className = 'dot' + (n === 0 ? ' active' : '');
    d.setAttribute('aria-label', 'Show slide ' + (n + 1));
    d.addEventListener('click', function () { go(n); restart(); });
    dotsBox.appendChild(d);
  });
  var dots = dotsBox.children;
  function go(n) {
    i = (n + slides.length) % slides.length;
    slides.forEach(function (s, k) { s.classList.toggle('active', k === i); });
    for (var k = 0; k < dots.length; k++) dots[k].classList.toggle('active', k === i);
    if (caption) caption.textContent = slides[i].getAttribute('data-caption') || '';
  }
  function restart() { clearInterval(timer); timer = setInterval(function () { go(i + 1); }, 4500); }
  hero.querySelector('.prev').addEventListener('click', function () { go(i - 1); restart(); });
  hero.querySelector('.next').addEventListener('click', function () { go(i + 1); restart(); });
  hero.addEventListener('mouseenter', function () { clearInterval(timer); });
  hero.addEventListener('mouseleave', restart);
  go(0); restart();
})();
