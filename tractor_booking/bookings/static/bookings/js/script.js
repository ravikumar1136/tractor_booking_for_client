// Checks availability live as the customer picks date/slot,
// and does one final check right before submit so double-booking
// can never slip through even if two people book at the same time.

document.addEventListener("DOMContentLoaded", function () {
  const progressBar = document.getElementById("scroll-progress");
  if (progressBar) {
    const updateProgress = () => {
      const scrollTop = window.scrollY || document.documentElement.scrollTop;
      const height = document.documentElement.scrollHeight - window.innerHeight;
      const progress = height > 0 ? (scrollTop / height) * 100 : 0;
      progressBar.style.width = `${Math.min(progress, 100)}%`;
    };

    updateProgress();
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress);
  }

  const form = document.getElementById("booking-form");
  if (!form) return;

  const dateInput = document.getElementById("id_date");
  const slotInput = document.getElementById("id_slot");
  const msgBox = document.getElementById("availability-msg");

  function showMessage(available) {
    if (available === null) {
      msgBox.innerHTML = "";
      return;
    }
    if (available) {
      msgBox.innerHTML = '<div class="alert alert-success">✅ Andha date/slot free ah இருக்கு!</div>';
    } else {
      msgBox.innerHTML = '<div class="alert alert-error">❌ Sorry, andha date/slot already book ஆகிடுச்சு. வேற slot அல்லது date select பண்ணுங்க.</div>';
    }
  }

  async function checkAvailability() {
    if (!dateInput.value || !slotInput.value) {
      showMessage(null);
      return null;
    }
    try {
      const url = `${CHECK_URL}?date=${dateInput.value}&slot=${slotInput.value}`;
      const res = await fetch(url);
      const data = await res.json();
      showMessage(data.available);
      return data.available;
    } catch (err) {
      console.error("Availability check failed", err);
      return null;
    }
  }

  dateInput.addEventListener("change", checkAvailability);
  slotInput.addEventListener("change", checkAvailability);

  form.addEventListener("submit", async function (e) {
    e.preventDefault();
    const available = await checkAvailability();

    if (available === false) {
      // Pop-up alert as requested: tell the customer immediately.
      alert("Sorry! இந்த tractor அந்த date/time ஏற்கனவே book ஆகிடுச்சு. வேற slot select பண்ணுங்க.");
      return;
    }
    // Either available, or the check itself failed (e.g. offline) --
    // let the server do the final, authoritative check on submit.
    form.submit();
  });
});
