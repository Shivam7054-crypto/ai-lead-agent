# Maison Solenne — hotel website

A static marketing site for a fictional coastal boutique hotel in Carmel-by-the-Sea.

## Pages

- `index.html` — home, stay dates bar, rooms preview
- `rooms.html` — Garden Room, Ocean Suite, Cypress Residence
- `dining.html` — Table Solenne menu
- `experiences.html` — spa, pool, gallery
- `booking.html` — reservation request form

## Run locally

From this folder:

```bash
python3 -m http.server 8080
```

Open [http://localhost:8080](http://localhost:8080).

The booking form validates dates in the browser and shows a confirmation message. It does not send email or charge a card.
