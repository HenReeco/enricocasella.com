/* Small enhancements. Every page works without this file. */
(function () {
  "use strict";

  // Menu button on small screens
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.hidden = false;
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Home page: sections fade in as they scroll into view, and their videos play while visible.
  // Skipped for visitors who have asked their device for reduced motion.
  var reveals = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  var clips = Array.prototype.slice.call(document.querySelectorAll("video[data-inview]"));
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reveals.length || clips.length) {
    // These clips have no player, so one button stops or starts them all.
    // They start stopped for visitors who have asked their device for reduced motion.
    var halted = calm;
    var update = function () {
      var height = window.innerHeight;
      reveals.forEach(function (el) {
        if (el.getBoundingClientRect().top < height * 0.9) { el.classList.add("in"); }
      });
      clips.forEach(function (clip) {
        var box = clip.getBoundingClientRect();
        var shown = Math.min(box.bottom, height) - Math.max(box.top, 0);
        var across = Math.min(box.right, window.innerWidth) - Math.max(box.left, 0);
        if (!halted && box.height && shown >= box.height * 0.4 && across >= box.width * 0.4) {
          if (clip.paused) {
            var started = clip.play();
            if (started && started.catch) { started.catch(function () {}); }
          }
        } else if (!clip.paused) {
          clip.pause();
        }
      });
    };
    if (clips.length) {
      var stop = document.createElement("button");
      var main = document.getElementById("main");
      stop.type = "button";
      stop.className = "motion-toggle";
      stop.textContent = halted ? "Play videos" : "Pause videos";
      stop.addEventListener("click", function () {
        halted = !halted;
        stop.textContent = halted ? "Play videos" : "Pause videos";
        update();
      });
      main.insertBefore(stop, main.firstChild);
    }
    // Main panel with several clips: each plays once, then the next starts. The dots show progress
    // and jump to any clip. Playing and pausing is left to update(), which only plays what is visible.
    Array.prototype.forEach.call(document.querySelectorAll(".hero-panel .slides"), function (box) {
      var slides = Array.prototype.slice.call(box.children);
      var dotsBox = box.parentNode.querySelector(".dots");
      var dots = Array.prototype.slice.call(dotsBox.querySelectorAll(".dot"));
      var current = 0;
      var timer = null;
      var fill = function (i, share) { dots[i].querySelector("i").style.width = Math.round(share * 100) + "%"; };
      var show = function (index) {
        current = (index + slides.length) % slides.length;
        clearTimeout(timer);
        slides.forEach(function (slide, i) {
          var clip = slide.querySelector("video");
          slide.hidden = i !== current;
          if (i === current) { dots[i].setAttribute("aria-current", "true"); } else { dots[i].removeAttribute("aria-current"); }
          fill(i, 0);
          if (clip) {
            clip.pause();
            if (i === current) { try { clip.currentTime = 0; } catch (e) { /* not loaded yet */ } }
          }
        });
        if (!slides[current].querySelector("video") && !halted) {
          timer = setTimeout(function () { show(current + 1); }, 5000);
        }
        update();
      };
      slides.forEach(function (slide, i) {
        var clip = slide.querySelector("video");
        if (!clip) { return; }
        clip.addEventListener("timeupdate", function () {
          if (i === current && clip.duration) { fill(i, clip.currentTime / clip.duration); }
        });
        clip.addEventListener("ended", function () { if (i === current) { show(current + 1); } });
      });
      dots.forEach(function (dot, i) { dot.addEventListener("click", function () { show(i); }); });
      dotsBox.hidden = false;
    });
    if (!calm && reveals.length) {
      reveals.forEach(function (el) { el.addEventListener("transitionend", update); });
      document.documentElement.classList.add("reveal-on");
    }
    window.addEventListener("scroll", update, { passive: true });
    Array.prototype.forEach.call(document.querySelectorAll(".rail"), function (rail) {
      rail.addEventListener("scroll", update, { passive: true });
    });
    window.addEventListener("resize", update);
    window.addEventListener("load", update);
    update();
  }

  // Sideways rows of cards: arrow buttons. Touch, trackpad and keyboard scrolling work without them.
  Array.prototype.forEach.call(document.querySelectorAll(".rail-wrap"), function (wrap) {
    var rail = wrap.querySelector(".rail");
    var buttons = wrap.querySelectorAll(".rail-buttons button");
    var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var sync = function () {
      buttons[0].disabled = rail.scrollLeft <= 2;
      buttons[1].disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 2;
    };
    Array.prototype.forEach.call(buttons, function (button) {
      button.addEventListener("click", function () {
        rail.scrollBy({ left: Number(button.dataset.dir) * rail.clientWidth * 0.8, behavior: still ? "auto" : "smooth" });
      });
    });
    wrap.querySelector(".rail-buttons").hidden = false;
    rail.addEventListener("scroll", sync, { passive: true });
    window.addEventListener("resize", sync);
    sync();
  });

  // Publication filters. The address can choose them in advance, for example
  // publications/?animal=turkeys&phenotype=behavior, and changing a filter updates the address.
  var form = document.querySelector(".pub-filter");
  if (form) {
    var count = document.querySelector(".pub-count");
    var items = Array.prototype.slice.call(document.querySelectorAll(".pub"));
    var years = Array.prototype.slice.call(document.querySelectorAll(".pub-year"));
    var selects = Array.prototype.slice.call(form.querySelectorAll("select"));
    var lists = ["animal", "technology", "phenotype"];
    var apply = function () {
      var shown = 0;
      items.forEach(function (li) {
        var ok = selects.every(function (select) {
          var want = select.value;
          if (!want) { return true; }
          var have = li.dataset[select.name] || "";
          return lists.indexOf(select.name) !== -1 ? have.split(" ").indexOf(want) !== -1 : have === want;
        });
        li.hidden = !ok;
        if (ok) { shown += 1; }
      });
      years.forEach(function (section) {
        section.hidden = !section.querySelector(".pub:not([hidden])");
      });
      count.textContent = shown === items.length ? shown + " publications"
        : "Showing " + shown + " of " + items.length + " publications";
    };
    var remember = function () {
      if (!window.history || !window.URLSearchParams) { return; }
      var query = new URLSearchParams();
      selects.forEach(function (select) { if (select.value) { query.set(select.name, select.value); } });
      var text = query.toString();
      window.history.replaceState(null, "", window.location.pathname + (text ? "?" + text : ""));
    };
    if (window.URLSearchParams) {
      var asked = new URLSearchParams(window.location.search);
      selects.forEach(function (select) {
        var value = asked.get(select.name);
        if (value && select.querySelector('option[value="' + value.replace(/[^a-z0-9-]/gi, "") + '"]')) {
          select.value = value;
        }
      });
    }
    form.hidden = false;
    form.addEventListener("change", function () { apply(); remember(); });
    form.addEventListener("reset", function () { setTimeout(function () { apply(); remember(); }, 0); });
    apply();
  }

  // Home page tiles for unpublished work: a short note appears where the tile was clicked.
  var wips = document.querySelectorAll("[data-wip]");
  if (wips.length) {
    var note = document.createElement("p");
    var noteTimer = null;
    note.className = "wip-note";
    note.setAttribute("role", "status");
    note.hidden = true;
    document.body.appendChild(note);
    var hideNote = function () { note.hidden = true; clearTimeout(noteTimer); };
    var showNote = function (tile, x, y) {
      var box = tile.getBoundingClientRect();
      if (!x && !y) { x = box.left + box.width / 2; y = box.top + box.height / 2; }
      note.textContent = tile.dataset.wip;
      note.hidden = false;
      var left = Math.max(8, Math.min(x - note.offsetWidth / 2, window.innerWidth - note.offsetWidth - 8));
      var top = y - note.offsetHeight - 12;
      if (top < 8) { top = y + 16; }
      note.style.left = left + window.scrollX + "px";
      note.style.top = top + window.scrollY + "px";
      clearTimeout(noteTimer);
      noteTimer = setTimeout(hideNote, 2500);
    };
    Array.prototype.forEach.call(wips, function (tile) {
      tile.addEventListener("click", function (event) {
        event.stopPropagation();
        showNote(tile, event.clientX, event.clientY);
      });
      tile.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") { event.preventDefault(); showNote(tile, 0, 0); }
      });
    });
    document.addEventListener("click", hideNote);
    document.addEventListener("keydown", function (event) { if (event.key === "Escape") { hideNote(); } });
    Array.prototype.forEach.call(document.querySelectorAll(".rail"), function (rail) {
      rail.addEventListener("scroll", hideNote, { passive: true });
    });
  }

  // Click a picture to see it larger
  var zooms = document.querySelectorAll("a.zoom");
  if (zooms.length && window.HTMLDialogElement) {
    var box = document.createElement("dialog");
    box.className = "lightbox";
    box.innerHTML = '<form method="dialog"><button class="button" aria-label="Close picture">Close</button></form>' +
      '<img alt=""><p></p>';
    document.body.appendChild(box);
    box.addEventListener("click", function (event) { if (event.target === box) { box.close(); } });
    Array.prototype.forEach.call(zooms, function (link) {
      link.addEventListener("click", function (event) {
        var small = link.querySelector("img");
        var caption = link.parentNode.querySelector("figcaption");
        event.preventDefault();
        box.querySelector("img").src = link.href;
        box.querySelector("img").alt = small ? small.alt : "";
        box.querySelector("p").textContent = caption ? caption.textContent : "";
        box.showModal();
      });
    });
  }
})();
