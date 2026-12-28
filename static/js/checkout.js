let pendingBookingId = null;
let checkoutBusy = false;

const checkoutSection =
    document.getElementById("checkoutSection");

const ticketSection =
    document.getElementById("ticketSection");

const paymentMessage =
    document.getElementById("paymentMessage");

const reserveButton =
    document.getElementById("reserveButton");

const payButton =
    document.getElementById("payButton");

const cancelButton =
    document.getElementById("cancelButton");


// ==============================
// API REQUEST
// ==============================

async function checkoutPost(url, data = {}) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(
            typeof result.detail === "string"
                ? result.detail
                : "Checkout failed."
        );
    }

    return result;
}


// ==============================
// RESET CHECKOUT
// ==============================

function cancelPendingOnReset() {
    if (pendingBookingId && !checkoutBusy) {
        const id = pendingBookingId;

        fetch(`/bookings/${id}/cancel`, {
            method: "POST",
            keepalive: true
        }).catch(() => {});

        pendingBookingId = null;
    }

    checkoutSection.hidden = true;
    ticketSection.hidden = true;

    paymentMessage.textContent = "";

    document.getElementById("ticketList")
        .replaceChildren();
}


// ==============================
// US 3.1 - CREATE BOOKING
// ==============================

reserveButton.addEventListener("click", async () => {
    if (!selectedSessionId || !selectedSeats.size) return;
    if (checkoutBusy || pendingBookingId) return;

    checkoutBusy = true;
    reserveButton.disabled = true;

    try {
        const booking = await checkoutPost("/bookings", {
            session_id: selectedSessionId,
            seat_ids: [...selectedSeats]
        });

        pendingBookingId = booking.booking_id;
        holdExpiresAt = booking.expires_at;

        document.getElementById("checkoutSummary").textContent =
            "Selected seats: " + booking.seat_ids.join(", ") +
            " | Total: " + booking.total + " " + booking.currency;

        paymentMessage.textContent = "";

        ticketSection.hidden = true;
        checkoutSection.hidden = false;

        document.getElementById("seatMessage").textContent =
            "Seats held. Complete payment or cancel.";

        checkoutSection.scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {
        document.getElementById("seatMessage").textContent =
            error.message;

        updateSeats();

    } finally {
        checkoutBusy = false;
    }
});


// ==============================
// US 3.2 - DEMO PAYMENT
// ==============================

payButton.addEventListener("click", async () => {
    if (!pendingBookingId || checkoutBusy) return;

    checkoutBusy = true;
    payButton.disabled = true;
    cancelButton.disabled = true;

    try {
        const success =
            document.getElementById("demoResult").value === "success";

        const result = await checkoutPost(
            `/bookings/${pendingBookingId}/payment`,
            {success: success}
        );

        pendingBookingId = null;
        checkoutSection.hidden = true;

        const ticketList = document.getElementById("ticketList");
        ticketList.replaceChildren();

        if (result.status === "confirmed") {

            result.tickets.forEach(ticket => {
                const card = document.createElement("article");
                card.className = "ticket-card";

                const title = document.createElement("h4");
                title.textContent = ticket.movie_title;

                const date = document.createElement("p");
                date.textContent =
                    "Date: " + ticket.date;

                const time = document.createElement("p");
                time.textContent =
                    "Time: " + ticket.time;

                const hall = document.createElement("p");
                hall.textContent =
                    "Hall: " + ticket.hall;

                const seat = document.createElement("p");
                seat.textContent =
                    "Seat: " + ticket.seat_id;

                const id = document.createElement("p");
                id.textContent =
                    "Ticket ID: " + ticket.ticket_id;

                const price = document.createElement("p");
                price.textContent =
                    "Price: " + ticket.price + " TRY";

                card.append(
                    title,
                    date,
                    time,
                    hall,
                    seat,
                    id,
                    price
                );

                ticketList.appendChild(card);
            });

            ticketSection.hidden = false;

            await loadSeats(selectedSessionId);

            document.getElementById("seatMessage").textContent =
                "Payment successful. Tickets issued.";

            ticketSection.scrollIntoView({
                behavior: "smooth"
            });

        } else {
            ticketSection.hidden = true;

            await loadSeats(selectedSessionId);

            document.getElementById("seatMessage").textContent =
                "Payment was not completed. Seats released or hold expired.";
        }

    } catch (error) {
        paymentMessage.textContent = error.message;

    } finally {
        checkoutBusy = false;
        payButton.disabled = false;
        cancelButton.disabled = false;
    }
});


// ==============================
// CANCEL BOOKING
// ==============================

cancelButton.addEventListener("click", async () => {
    if (!pendingBookingId || checkoutBusy) return;

    checkoutBusy = true;

    try {
        await checkoutPost(
            `/bookings/${pendingBookingId}/cancel`
        );

        pendingBookingId = null;
        checkoutSection.hidden = true;
        ticketSection.hidden = true;

        if (selectedSessionId) {
            await loadSeats(selectedSessionId);
        }

        document.getElementById("seatMessage").textContent =
            "Booking cancelled. Seats released.";

    } catch (error) {
        paymentMessage.textContent = error.message;

    } finally {
        checkoutBusy = false;
    }
});
// Display the server's hold expiry while checkout is open.
let holdExpiresAt = 0;
const holdMessage = document.createElement("p");
holdMessage.setAttribute("role", "status");
checkoutSection.insertBefore(holdMessage, paymentMessage);

function updateHoldClock() {
    if (!pendingBookingId || !holdExpiresAt) {
        holdMessage.textContent = "";
        return;
    }
    const seconds = Math.max(0, Math.ceil(holdExpiresAt - Date.now() / 1000));
    holdMessage.textContent = "Seat hold remaining: " +
        Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
    if (seconds === 0 && !checkoutBusy) {
        pendingBookingId = null;
        holdExpiresAt = 0;
        checkoutSection.hidden = true;
        if (selectedSessionId) {
            loadSeats(selectedSessionId).then(() => {
                document.getElementById("seatMessage").textContent =
                    "Seat hold expired. Please select seats again.";
            });
        }
    }
}

setInterval(updateHoldClock, 1000);
