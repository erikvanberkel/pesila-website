/* Cookie consent: Google Analytics only loads after the visitor accepts. */
(function () {
  "use strict";

  var GA_ID = "G-69BZRSS6JF";
  var STORAGE_KEY = "pesila_cookie_consent";
  var banner = null;
  var analyticsLoaded = false;

  function readChoice() {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch (e) {
      return null;
    }
  }

  function saveChoice(choice) {
    try {
      localStorage.setItem(STORAGE_KEY, choice);
    } catch (e) {
      /* storage unavailable: the banner returns on the next visit */
    }
  }

  function loadAnalytics() {
    window["ga-disable-" + GA_ID] = false;
    if (analyticsLoaded) return;
    analyticsLoaded = true;

    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };
    window.gtag("js", new Date());
    window.gtag("config", GA_ID);

    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(script);
  }

  function stopAnalytics() {
    window["ga-disable-" + GA_ID] = true;
    var names = ["_ga", "_ga_" + GA_ID.replace("G-", "")];
    var domains = ["", "; domain=" + location.hostname, "; domain=." + location.hostname.replace(/^www\./, "")];
    names.forEach(function (name) {
      domains.forEach(function (domain) {
        document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + domain;
      });
    });
  }

  function closeBanner(returnFocusTo) {
    if (!banner) return;
    banner.remove();
    banner = null;
    if (returnFocusTo && document.contains(returnFocusTo)) returnFocusTo.focus();
  }

  function showBanner(trigger) {
    if (banner) {
      banner.focus();
      return;
    }

    banner = document.createElement("div");
    banner.className = "cookie-banner";
    banner.setAttribute("role", "region");
    banner.setAttribute("aria-label", "Cookiemelding");
    banner.tabIndex = -1;
    banner.innerHTML =
      '<p class="cookie-banner-title">Cookies</p>' +
      '<p>Wij gebruiken analytische cookies van Google Analytics om te zien hoe onze website wordt gebruikt. Vind je dat goed? <a href="/privacy.html">Meer informatie</a></p>' +
      '<div class="cookie-banner-actions">' +
      '<button type="button" data-consent="denied">Weigeren</button>' +
      '<button type="button" data-consent="granted">Accepteren</button>' +
      "</div>";

    banner.addEventListener("click", function (event) {
      var button = event.target.closest("[data-consent]");
      if (!button) return;
      var choice = button.getAttribute("data-consent");
      saveChoice(choice);
      if (choice === "granted") {
        loadAnalytics();
      } else {
        stopAnalytics();
      }
      closeBanner(trigger);
    });

    // Right after the skip link, so keyboard users reach it early
    var skipLink = document.querySelector(".skip-link");
    document.body.insertBefore(banner, skipLink ? skipLink.nextSibling : document.body.firstChild);

    if (trigger) banner.focus();
  }

  // "Cookievoorkeuren wijzigen" buttons (privacy page) reopen the banner
  document.addEventListener("click", function (event) {
    var trigger = event.target.closest("[data-cookie-settings]");
    if (trigger) showBanner(trigger);
  });

  var choice = readChoice();
  if (choice === "granted") {
    loadAnalytics();
  } else if (choice !== "denied") {
    showBanner(null);
  }
})();
