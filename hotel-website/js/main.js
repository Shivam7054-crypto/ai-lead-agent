const header = document.querySelector(".site-header");
const toggle = document.querySelector(".menu-toggle");
const links = document.querySelector(".nav-links");

if (header) {
  const onScroll = () => header.classList.toggle("scrolled", window.scrollY > 24);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });
}

if (toggle && links) {
  toggle.addEventListener("click", () => {
    const open = links.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(open));
  });
}

const bookingForm = document.querySelector("#booking-form");
if (bookingForm) {
  const notice = document.querySelector("#booking-notice");
  const checkIn = bookingForm.querySelector("[name=checkin]");
  const checkOut = bookingForm.querySelector("[name=checkout]");
  const today = new Date().toISOString().slice(0, 10);
  if (checkIn) checkIn.min = today;
  if (checkOut) checkOut.min = today;

  checkIn?.addEventListener("change", () => {
    if (checkOut && checkIn.value) checkOut.min = checkIn.value;
  });

  bookingForm.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!bookingForm.checkValidity()) {
      bookingForm.reportValidity();
      return;
    }
    if (checkIn && checkOut && checkOut.value <= checkIn.value) {
      checkOut.setCustomValidity("Check-out must be after check-in.");
      checkOut.reportValidity();
      checkOut.setCustomValidity("");
      return;
    }
    if (notice) {
      const room = bookingForm.querySelector("[name=room]")?.value || "a room";
      notice.textContent = `Request received for ${room}. Our concierge will confirm availability by email within a few hours.`;
      notice.classList.add("show");
    }
    bookingForm.reset();
  });
}

const year = document.querySelector("[data-year]");
if (year) year.textContent = String(new Date().getFullYear());
