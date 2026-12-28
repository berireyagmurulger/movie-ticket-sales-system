let selectedMovieId = null;
let selectedSessionId = null;
let selectedSeats = new Set();
let seatVersion = 0;

const moviePosters = {
    "Interstellar":
        "https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",

    "The Dark Knight":
        "https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg",

    "Amelie":
        "https://image.tmdb.org/t/p/w500/oTKduWL2tpIKEmkAqF4mFEAWAsv.jpg"
};


// ==============================
// US 2.1 - BROWSE MOVIES
// ==============================

async function loadMovies() {
    const movieList = document.getElementById("movieList");

    try {
        const response = await fetch("/movies");

        if (!response.ok) {
            throw new Error("Could not load movies.");
        }

        const movies = await response.json();

        movieList.replaceChildren();

        if (movies.length === 0) {
            movieList.textContent = "No movies available.";
            return;
        }

        movies.forEach(movie => {
            const card = document.createElement("article");
            card.className = "movie-card";

            const poster = document.createElement("div");
            poster.className = "poster";

            if (moviePosters[movie.title]) {
                const image = document.createElement("img");

                image.src = moviePosters[movie.title];
                image.alt = movie.title + " poster";

                image.onerror = () => {
                    poster.textContent = "CINEMA";
                };

                poster.appendChild(image);
            } else {
                poster.textContent = "CINEMA";
            }

            const info = document.createElement("div");
            info.className = "movie-info";

            const title = document.createElement("h3");
            title.textContent = movie.title;

            const genre = document.createElement("p");
            genre.textContent = "Genre: " + movie.genre;

            const duration = document.createElement("p");
            duration.textContent =
                "Duration: " + movie.duration + " min";

            const rating = document.createElement("p");
            rating.textContent = "Age Rating: " + movie.rating;

            const button = document.createElement("button");
            button.type = "button";
            button.className = "btn btn-gold";
            button.textContent = "View Details";

            button.addEventListener("click", () => {
                showMovie(movie.id);
            });

            info.append(
                title,
                genre,
                duration,
                rating,
                button
            );

            card.append(poster, info);
            movieList.appendChild(card);
        });

    } catch (error) {
        movieList.textContent = error.message;
    }
}


// ==============================
// US 2.2 - MOVIE DETAILS
// ==============================

async function showMovie(movieId) {
    resetSeats();

    selectedMovieId = movieId;
    const version = seatVersion;

    const selected = document.getElementById("selectedMovie");
    const dates = document.getElementById("screeningDates");
    const sessions = document.getElementById("sessions");
    const message = document.getElementById("message");

    selected.textContent = "Loading movie details...";
    dates.replaceChildren();
    sessions.replaceChildren();
    message.textContent = "";

    try {
        const response = await fetch(`/movies/${movieId}`);

        if (!response.ok) {
            throw new Error("Movie not found.");
        }

        const movie = await response.json();

        const sessionResponse = await fetch(
            `/movies/${movieId}/sessions`
        );

        if (!sessionResponse.ok) {
            throw new Error("Could not load screenings.");
        }

        const screeningList = await sessionResponse.json();

        if (version !== seatVersion) return;

        const title = document.createElement("h3");
        title.textContent = movie.title;

        const description = document.createElement("p");
        description.className = "muted";
        description.textContent = movie.description;

        const details = document.createElement("p");
        details.className = "muted";
        details.textContent =
            `${movie.genre} | ${movie.duration} min | ${movie.rating}`;

        selected.replaceChildren(title, description, details);

        if (!screeningList.length) {
            dates.textContent = "No available screenings.";
            return;
        }

        const uniqueDates = [
            ...new Set(screeningList.map(s => s.date))
        ].sort();

        uniqueDates.forEach(date => {
            const button = document.createElement("button");

            button.type = "button";
            button.className = "btn btn-date";
            button.textContent = formatDate(date);

            button.addEventListener("click", () => {
                resetSeats();

                dates.querySelectorAll(".btn-date")
                    .forEach(btn => {
                        btn.classList.remove("active");
                    });

                button.classList.add("active");

                displaySessions(
                    screeningList.filter(s => s.date === date)
                );
            });

            dates.appendChild(button);
        });

        document.getElementById("booking").scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {
        message.textContent = error.message;
    }
}


function formatDate(dateString) {
    const date = new Date(dateString + "T12:00:00");

    return date.toLocaleDateString("en-US", {
        weekday: "short",
        month: "short",
        day: "numeric"
    });
}


// ==============================
// SCREENING SELECTION
// ==============================

function displaySessions(sessions) {
    const container = document.getElementById("sessions");
    const message = document.getElementById("message");

    container.replaceChildren();
    message.textContent = "Available showtimes:";

    sessions.forEach(session => {
        const item = document.createElement("div");
        item.className = "session";

        const time = document.createElement("p");
        time.textContent = session.time + " | " + session.hall;

        const button = document.createElement("button");
        button.type = "button";
        button.className = "btn btn-gold";
        button.textContent = "Select";

        button.addEventListener("click", () => {
            selectSession(session.session_id);
        });

        item.append(time, button);
        container.appendChild(item);
    });
}


async function selectSession(sessionId) {
    resetSeats();

    const version = seatVersion;
    const message = document.getElementById("message");

    try {
        const response = await fetch(
            `/movies/${selectedMovieId}/select-session`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    session_id: sessionId
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Selection failed.");
        }

        if (version !== seatVersion) return;

        message.textContent =
            "Screening selected: " +
            result.selection.date + " at " +
            result.selection.time + " in " +
            result.selection.hall_name;

        await loadSeats(sessionId);

    } catch (error) {
        message.textContent = error.message;
    }
}


// ==============================
// US 3.1 - SEAT SELECTION
// ==============================

function resetSeats() {
    if (typeof cancelPendingOnReset === "function") {
        cancelPendingOnReset();
    }

    selectedSessionId = null;
    selectedSeats.clear();
    seatVersion++;

    document.getElementById("seatSection").hidden = true;
    document.getElementById("seatMap").replaceChildren();
    document.getElementById("seatMessage").textContent = "";

    updateSeats();
}


function updateSeats() {
    const selected = document.getElementById("selectedSeats");
    const button = document.getElementById("reserveButton");

    selected.textContent = selectedSeats.size
        ? "Selected seats: " + [...selectedSeats].join(", ")
        : "No seats selected.";

    button.disabled =
        !selectedSessionId || selectedSeats.size === 0;
}


async function loadSeats(sessionId) {
    selectedSessionId = sessionId;
    selectedSeats.clear();

    const version = ++seatVersion;

    const section = document.getElementById("seatSection");
    const map = document.getElementById("seatMap");
    const message = document.getElementById("seatMessage");

    section.hidden = false;
    map.textContent = "Loading seats...";
    message.textContent = "";

    updateSeats();

    try {
        const response = await fetch(
            `/sessions/${sessionId}/seats`
        );

        if (!response.ok) {
            throw new Error("Could not load seats.");
        }

        const data = await response.json();

        if (version !== seatVersion) return;

        map.replaceChildren();

        data.seats.forEach(seat => {
            const button = document.createElement("button");

            button.type = "button";
            button.className = "seat-button";
            button.textContent = seat.seat_id;
            button.disabled = !seat.available;

            button.addEventListener("click", () => {
                if (seat.available === false) return;

                if (selectedSeats.has(seat.seat_id)) {
                    selectedSeats.delete(seat.seat_id);
                } else {
                    selectedSeats.add(seat.seat_id);
                }

                button.classList.toggle(
                    "selected",
                    selectedSeats.has(seat.seat_id)
                );

                updateSeats();
            });

            map.appendChild(button);
        });

        section.scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {
        if (version !== seatVersion) return;

        map.replaceChildren();
        message.textContent = error.message;
    }
}


// ==============================
// CURRENT USER
// ==============================

const currentUser = sessionStorage.getItem("cinemaUser");
const logoutButton = document.getElementById("logoutButton");

if (currentUser) {
    document.getElementById("loginLink").style.display = "none";
    document.getElementById("registerLink").style.display = "none";

    document.getElementById("welcomeUser").textContent =
        "Welcome, " + currentUser;

    if (logoutButton) {
        logoutButton.style.display = "inline-block";
    }
}

if (logoutButton) {
    logoutButton.addEventListener("click", () => {
        sessionStorage.removeItem("cinemaUser");
        window.location.href = "/";
    });
}

loadMovies();