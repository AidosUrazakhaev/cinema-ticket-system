PRAGMA foreign_keys = ON;

CREATE TABLE customers (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'customer',
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE movies (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  genre TEXT NOT NULL,
  duration INTEGER NOT NULL,
  rating TEXT NOT NULL,
  description TEXT NOT NULL,
  poster TEXT NOT NULL,
  featured INTEGER DEFAULT 0
);
CREATE TABLE halls (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE seats (
  id INTEGER PRIMARY KEY,
  hall_id INTEGER NOT NULL REFERENCES halls(id),
  row_no INTEGER NOT NULL,
  seat_no INTEGER NOT NULL,
  kind TEXT NOT NULL DEFAULT 'standard',
  UNIQUE(hall_id, row_no, seat_no)
);
CREATE TABLE showtimes (
  id INTEGER PRIMARY KEY,
  movie_id INTEGER NOT NULL REFERENCES movies(id),
  hall_id INTEGER NOT NULL REFERENCES halls(id),
  starts_at TEXT NOT NULL,
  price INTEGER NOT NULL
);
CREATE TABLE bookings (
  id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  showtime_id INTEGER NOT NULL REFERENCES showtimes(id),
  booked_at TEXT DEFAULT CURRENT_TIMESTAMP,
  status TEXT NOT NULL DEFAULT 'confirmed' CHECK(status IN ('confirmed', 'cancelled'))
);
CREATE TABLE tickets (
  id INTEGER PRIMARY KEY,
  booking_id INTEGER NOT NULL REFERENCES bookings(id),
  showtime_id INTEGER NOT NULL REFERENCES showtimes(id),
  seat_id INTEGER NOT NULL REFERENCES seats(id),
  price_paid INTEGER NOT NULL,
  ticket_code TEXT,
  checked_in INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX tickets_showtime_seat ON tickets(showtime_id, seat_id);
CREATE TABLE favorites (
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  movie_id INTEGER NOT NULL REFERENCES movies(id),
  PRIMARY KEY(customer_id, movie_id)
);
CREATE TABLE reviews (
  id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  movie_id INTEGER NOT NULL REFERENCES movies(id),
  rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
  comment TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(customer_id, movie_id)
);
CREATE TABLE promo_codes (
  id INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  discount_percent INTEGER NOT NULL CHECK(discount_percent BETWEEN 1 AND 80),
  expires_at TEXT NOT NULL,
  uses_left INTEGER NOT NULL DEFAULT 100,
  active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE promo_uses (
  id INTEGER PRIMARY KEY,
  promo_id INTEGER NOT NULL REFERENCES promo_codes(id),
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  booking_id INTEGER NOT NULL REFERENCES bookings(id),
  UNIQUE(promo_id, customer_id)
);

