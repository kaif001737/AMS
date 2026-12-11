/**
 * AMS College of Engineering — Official Landing Page & AI Chatbot Scripts
 */
(() => {
  "use strict";

  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // --------------------------------------------------------------------------
  // Toast Utility
  // --------------------------------------------------------------------------
  const toastEl = document.getElementById("toast");
  let toastTimer = null;

  function showToast(message) {
    if (!toastEl) return;
    toastEl.textContent = message;
    toastEl.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toastEl.hidden = true;
    }, 2800);
  }

  // --------------------------------------------------------------------------
  // Scroll Progress Bar, Navbar Scroll-Spy & Hero Parallax
  // --------------------------------------------------------------------------
  const scrollProgress = document.getElementById("scrollProgress");
  const navbar = document.getElementById("navbar");
  const heroBg = document.getElementById("heroBg");
  const navLinks = Array.from(document.querySelectorAll(".nav-link"));
  const sections = navLinks
    .map((link) => {
      const id = link.getAttribute("href");
      return id && id.startsWith("#") ? document.querySelector(id) : null;
    })
    .filter(Boolean);

  let ticking = false;

  function onScrollUpdate() {
    const scrollY = window.scrollY;
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    if (scrollProgress && docHeight > 0) {
      const pct = Math.min(100, Math.max(0, (scrollY / docHeight) * 100));
      scrollProgress.style.width = `${pct.toFixed(2)}%`;
    }

    if (navbar) {
      navbar.classList.toggle("scrolled", scrollY > 24);
    }

    if (heroBg && !prefersReducedMotion && scrollY < window.innerHeight * 1.2) {
      const offset = scrollY * 0.16;
      heroBg.style.transform = `translate3d(0, ${offset}px, 0) scale(1.05)`;
    }

    const triggerLine = scrollY + 140;
    let currentId = "";
    for (const sec of sections) {
      if (sec.offsetTop <= triggerLine) {
        currentId = `#${sec.id}`;
      }
    }
    navLinks.forEach((link) => {
      link.classList.toggle("active", link.getAttribute("href") === currentId);
    });

    ticking = false;
  }

  window.addEventListener(
    "scroll",
    () => {
      if (!ticking) {
        window.requestAnimationFrame(onScrollUpdate);
        ticking = true;
      }
    },
    { passive: true }
  );
  onScrollUpdate();

  // Mobile Menu Drawer
  const menuToggle = document.getElementById("menuToggle");
  const navLinksContainer = document.getElementById("navLinks");

  if (menuToggle && navLinksContainer) {
    menuToggle.addEventListener("click", () => {
      const isOpen = navLinksContainer.classList.toggle("open");
      menuToggle.setAttribute("aria-expanded", String(isOpen));
    });

    navLinksContainer.querySelectorAll("a").forEach((anchor) => {
      anchor.addEventListener("click", () => {
        navLinksContainer.classList.remove("open");
        menuToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // --------------------------------------------------------------------------
  // Scroll-Reveal Choreography & Animated KPI Counters
  // --------------------------------------------------------------------------
  const revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !prefersReducedMotion) {
    const revealObserver = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -30px 0px" }
    );
    revealEls.forEach((el) => revealObserver.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("is-visible"));
  }

  const counterEls = document.querySelectorAll(".count-num");
  function animateCounter(el) {
    const target = parseFloat(el.dataset.count || "0");
    const decimals = parseInt(el.dataset.decimals || "0", 10);
    const suffix = el.dataset.suffix || "";

    if (prefersReducedMotion) {
      el.textContent = `${target.toFixed(decimals)}${suffix}`;
      return;
    }

    const duration = 1150;
    const startTime = performance.now();

    function step(now) {
      const elapsed = now - startTime;
      const progress = Math.min(1, elapsed / duration);
      const eased = 1 - Math.pow(1 - progress, 3);
      const current = target * eased;
      el.textContent = `${current.toFixed(decimals)}${suffix}`;
      if (progress < 1) {
        requestAnimationFrame(step);
      } else {
        el.textContent = `${target.toFixed(decimals)}${suffix}`;
      }
    }
    requestAnimationFrame(step);
  }

  if ("IntersectionObserver" in window) {
    const countObserver = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            animateCounter(entry.target);
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.35 }
    );
    counterEls.forEach((el) => countObserver.observe(el));
  } else {
    counterEls.forEach(animateCounter);
  }

  // --------------------------------------------------------------------------
  // Programs Filter & Apply Pre-fill
  // --------------------------------------------------------------------------
  const filterBtns = document.querySelectorAll(".filter-btn");
  const programCards = document.querySelectorAll(".program-card");

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const filter = btn.dataset.filter || "all";
      filterBtns.forEach((b) => {
        b.classList.toggle("active", b === btn);
        b.setAttribute("aria-selected", String(b === btn));
      });

      programCards.forEach((card) => {
        const match = filter === "all" || card.dataset.category === filter;
        card.classList.toggle("is-hidden", !match);
        if (match) {
          card.classList.add("is-visible");
        }
      });
    });
  });

  const programSelect = document.getElementById("programSelect");
  const admissionFormShell = document.getElementById("admission-form");

  document.querySelectorAll(".apply-prog-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const progName = btn.dataset.program || "";
      if (programSelect && progName) {
        programSelect.value = progName;
        programSelect.classList.add("select-flash");
        setTimeout(() => programSelect.classList.remove("select-flash"), 1400);
      }
      if (admissionFormShell) {
        admissionFormShell.scrollIntoView({ behavior: prefersReducedMotion ? "auto" : "smooth" });
      }
    });
  });

  // Copy TNEA Code
  const copyTneaBtn = document.getElementById("copyTneaBtn");
  if (copyTneaBtn) {
    copyTneaBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText("1101");
        showToast("TNEA Counselling Code 1101 copied!");
      } catch {
        showToast("TNEA Counselling Code: 1101");
      }
    });
  }

  // --------------------------------------------------------------------------
  // Eligibility Pathway Tabs
  // --------------------------------------------------------------------------
  const eligTabs = document.querySelectorAll(".elig-tab");
  const eligPanels = document.querySelectorAll(".elig-panel");

  eligTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const key = tab.dataset.tab;
      eligTabs.forEach((t) => {
        t.classList.toggle("active", t === tab);
        t.setAttribute("aria-selected", String(t === tab));
      });
      eligPanels.forEach((panel) => {
        panel.classList.toggle("active", panel.id === `panel-${key}`);
      });
    });
  });

  // --------------------------------------------------------------------------
  // Admission Enquiry Form Submission
  // --------------------------------------------------------------------------
  const enquiryForm = document.getElementById("enquiryForm");
  const formAlert = document.getElementById("formAlert");
  const submitEnquiryBtn = document.getElementById("submitEnquiryBtn");
  const enquirySuccess = document.getElementById("enquirySuccess");
  const enquirySuccessMsg = document.getElementById("enquirySuccessMsg");
  const enquiryRefId = document.getElementById("enquiryRefId");
  const newEnquiryBtn = document.getElementById("newEnquiryBtn");

  if (enquiryForm) {
    enquiryForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (formAlert) formAlert.hidden = true;

      const payload = {
        full_name: document.getElementById("fullName")?.value.trim() || "",
        phone: document.getElementById("phoneInput")?.value.trim() || "",
        email: document.getElementById("emailInput")?.value.trim() || "",
        city: document.getElementById("cityInput")?.value.trim() || "",
        program: document.getElementById("programSelect")?.value || "",
        entry_mode: document.getElementById("entryModeSelect")?.value || "",
        cutoff_or_score: document.getElementById("scoreInput")?.value.trim() || "",
        hostel_needed: Boolean(document.getElementById("hostelNeed")?.checked),
        transport_needed: Boolean(document.getElementById("transportNeed")?.checked),
      };

      const originalText = submitEnquiryBtn ? submitEnquiryBtn.textContent : "";
      if (submitEnquiryBtn) {
        submitEnquiryBtn.disabled = true;
        submitEnquiryBtn.textContent = "Submitting Enquiry...";
      }

      try {
        const res = await fetch("/api/admission-enquiry", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();

        if (!res.ok || !data.success) {
          if (formAlert) {
            formAlert.textContent = data.error || "Please verify all required fields and try again.";
            formAlert.hidden = false;
          }
        } else {
          enquiryForm.hidden = true;
          if (enquirySuccess) enquirySuccess.hidden = false;
          if (enquirySuccessMsg) enquirySuccessMsg.textContent = data.message;
          if (enquiryRefId) enquiryRefId.textContent = data.reference_id;
          showToast(`Enquiry Registered • ${data.reference_id}`);
        }
      } catch {
        if (formAlert) {
          formAlert.textContent = "Network error while submitting. Please try again.";
          formAlert.hidden = false;
        }
      } finally {
        if (submitEnquiryBtn) {
          submitEnquiryBtn.disabled = false;
          submitEnquiryBtn.textContent = originalText;
        }
      }
    });
  }

  if (newEnquiryBtn && enquiryForm && enquirySuccess) {
    newEnquiryBtn.addEventListener("click", () => {
      enquiryForm.reset();
      enquirySuccess.hidden = true;
      enquiryForm.hidden = false;
    });
  }

  // --------------------------------------------------------------------------
  // Floating AI Chatbot Module (Gemini API + Built-in Fallback)
  // --------------------------------------------------------------------------
  const chatToggleBtn = document.getElementById("chatToggleBtn");
  const heroOpenChat = document.getElementById("heroOpenChat");
  const chatWidget = document.getElementById("chatWidget");
  const chatCloseBtn = document.getElementById("chatCloseBtn");
  const chatMessages = document.getElementById("chatMessages");
  const chatForm = document.getElementById("chatForm");
  const chatInput = document.getElementById("chatInput");
  const chatSendBtn = document.getElementById("chatSendBtn");
  const chatChips = document.getElementById("chatChips");
  const chatStatusBadge = document.getElementById("chatStatusBadge");
  const chatKeyToggle = document.getElementById("chatKeyToggle");
  const chatKeyDrawer = document.getElementById("chatKeyDrawer");
  const geminiKeyInput = document.getElementById("geminiKeyInput");
  const saveGeminiKeyBtn = document.getElementById("saveGeminiKeyBtn");
  const clearGeminiKeyBtn = document.getElementById("clearGeminiKeyBtn");

  const SESSION_KEY_NAME = "ams_gemini_key";
  const chatHistory = [];

  function getClientGeminiKey() {
    return (sessionStorage.getItem(SESSION_KEY_NAME) || "").trim();
  }

  function refreshChatStatusBadge(mode) {
    if (!chatStatusBadge) return;
    const hasServerKey = document.body.dataset.hasServerKey === "true";
    if (mode === "gemini" || hasServerKey || getClientGeminiKey()) {
      chatStatusBadge.textContent = "Powered by Gemini AI";
    } else {
      chatStatusBadge.textContent = "Admissions & Campus Guide";
    }
  }
  refreshChatStatusBadge();

  function setChatOpen(open) {
    if (!chatWidget || !chatToggleBtn) return;
    chatWidget.hidden = !open;
    chatToggleBtn.classList.toggle("is-open", open);
    chatToggleBtn.setAttribute("aria-expanded", String(open));
    if (open && chatInput) {
      setTimeout(() => chatInput.focus(), 80);
    }
  }

  if (chatToggleBtn) {
    chatToggleBtn.addEventListener("click", () => {
      const isOpen = !chatWidget.hidden;
      setChatOpen(!isOpen);
    });
  }

  if (heroOpenChat) {
    heroOpenChat.addEventListener("click", () => setChatOpen(true));
  }

  if (chatCloseBtn) {
    chatCloseBtn.addEventListener("click", () => setChatOpen(false));
  }

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && chatWidget && !chatWidget.hidden) {
      setChatOpen(false);
    }
  });

  if (chatKeyToggle && chatKeyDrawer) {
    chatKeyToggle.addEventListener("click", () => {
      chatKeyDrawer.hidden = !chatKeyDrawer.hidden;
      if (!chatKeyDrawer.hidden && geminiKeyInput) {
        geminiKeyInput.value = getClientGeminiKey();
        geminiKeyInput.focus();
      }
    });
  }

  if (saveGeminiKeyBtn && geminiKeyInput) {
    saveGeminiKeyBtn.addEventListener("click", () => {
      const val = geminiKeyInput.value.trim();
      if (!val) {
        showToast("Please paste a valid Gemini API key.");
        return;
      }
      sessionStorage.setItem(SESSION_KEY_NAME, val);
      refreshChatStatusBadge("gemini");
      if (chatKeyDrawer) chatKeyDrawer.hidden = true;
      showToast("Gemini API key enabled for this session!");
    });
  }

  if (clearGeminiKeyBtn && geminiKeyInput) {
    clearGeminiKeyBtn.addEventListener("click", () => {
      sessionStorage.removeItem(SESSION_KEY_NAME);
      geminiKeyInput.value = "";
      refreshChatStatusBadge();
      showToast("Session Gemini API key cleared.");
    });
  }

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatBotText(raw) {
    const safe = escapeHtml(raw);
    const lines = safe.split(/\r?\n/);
    let html = "";
    let inList = false;

    for (const line of lines) {
      const trimmed = line.trim();
      const formatted = trimmed
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/\*(.+?)\*/g, "<em>$1</em>");

      if (trimmed.startsWith("- ") || trimmed.startsWith("• ")) {
        if (!inList) {
          html += "<ul>";
          inList = true;
        }
        html += `<li>${formatted.slice(2)}</li>`;
      } else {
        if (inList) {
          html += "</ul>";
          inList = false;
        }
        if (formatted) {
          html += `<p style="margin:0 0 0.45rem;">${formatted}</p>`;
        }
      }
    }
    if (inList) html += "</ul>";
    return html || safe;
  }

  function appendMessage(role, text, hint) {
    if (!chatMessages) return null;
    const wrapper = document.createElement("div");
    wrapper.className = `chat-msg ${role}`;

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";
    if (role === "bot") {
      bubble.innerHTML = formatBotText(text);
    } else {
      bubble.textContent = text;
    }
    wrapper.appendChild(bubble);

    if (hint) {
      const hintEl = document.createElement("span");
      hintEl.className = "msg-hint";
      hintEl.textContent = hint;
      wrapper.appendChild(hintEl);
    }

    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return wrapper;
  }

  function appendTypingIndicator() {
    if (!chatMessages) return null;
    const wrapper = document.createElement("div");
    wrapper.className = "chat-msg bot";
    wrapper.innerHTML =
      '<div class="msg-bubble"><span class="typing-dots"><span></span><span></span><span></span></span></div>';
    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return wrapper;
  }

  async function sendChatMessage(userText) {
    const trimmed = userText.trim();
    if (!trimmed) return;

    appendMessage("user", trimmed);
    if (chatInput) chatInput.value = "";
    if (chatSendBtn) chatSendBtn.disabled = true;

    const typingEl = appendTypingIndicator();
    const headers = { "Content-Type": "application/json" };
    const clientKey = getClientGeminiKey();
    if (clientKey) {
      headers["X-Gemini-Api-Key"] = clientKey;
    }

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers,
        body: JSON.stringify({
          message: trimmed,
          history: chatHistory.slice(-8),
        }),
      });
      const data = await res.json();
      if (typingEl) typingEl.remove();

      if (!res.ok) {
        appendMessage("bot", data.error || "Sorry, I could not process that question.");
        return;
      }

      const replyText = data.reply || "How else can I help you with AMS College of Engineering?";
      const hintText =
        data.mode === "gemini"
          ? `Answered via Gemini (${data.model})`
          : data.error_hint || null;

      refreshChatStatusBadge(data.mode);
      appendMessage("bot", replyText, hintText);

      chatHistory.push({ role: "user", text: trimmed });
      chatHistory.push({ role: "model", text: replyText });
    } catch {
      if (typingEl) typingEl.remove();
      appendMessage("bot", "Connection error while contacting the assistant. Please try again.");
    } finally {
      if (chatSendBtn) chatSendBtn.disabled = false;
      if (chatInput) chatInput.focus();
    }
  }

  if (chatForm && chatInput) {
    chatForm.addEventListener("submit", (e) => {
      e.preventDefault();
      sendChatMessage(chatInput.value);
    });
  }

  if (chatChips) {
    chatChips.querySelectorAll(".chip-btn").forEach((chip) => {
      chip.addEventListener("click", () => {
        const prompt = chip.dataset.prompt || chip.textContent || "";
        sendChatMessage(prompt);
      });
    });
  }
})();
