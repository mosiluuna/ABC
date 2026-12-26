document.addEventListener("DOMContentLoaded", function(){

    const targetDate = new Date(2026, 10, 30, 23, 59, 59).getTime();

    const countdown = setInterval(() =>{
        const now= new Date().getTime();
        const difference = targetDate - now;

        const daysEl = document.getElementById('days');
        const hoursEl = document.getElementById('hours');
        const minutesEl = document.getElementById('minutes');
        const secondsEl = document.getElementById('seconds');

        if (!daysEl || !hoursEl || !minutesEl || !secondsEl) return;

        if (difference <0){
            clearInterval(countdown);
            const container = document.querySelector(".countdown-container");
            if (container){
                container.innerHTML = "<h2 class='text-white'> Sale Ended </h2>";
            }
            return;
            }

        const days= Math.floor(difference / (1000 * 60 * 60 * 24));
        const hours= Math.floor((difference % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60 ));
        const minutes = Math.floor((difference % (1000 * 60 * 60 )) /(1000 * 60) );
        const seconds = Math.floor((difference % (1000 * 60)) / 1000);

        daysEl.innerText = days <10 ? '0' + days:days;
        hoursEl.innerText = hours <10 ? '0' + hours:hours;
        minutesEl.innerText = minutes <10 ? '0' + minutes:minutes;
        secondsEl.innerText = seconds <10 ? '0' + seconds:seconds;
        }, 1000 );
        });

function showToast(message){

    const toast = document.getElementById("toast");
    const text = document.getElementById("toast-text");

    if (message) {
        text.textContent = message;
    }
    toast.classList.add("show");

    setTimeout(function(){
        toast.classList.remove("show");
    },2000);

}

document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-add-cart]");
    if (!btn) return;
    e.preventDefault();

    var title = btn.dataset.title || "Product";

    fetch(btn.href, { headers: { "X-Requested-With": "XMLHttpRequest" } })
        .then(function (res) {
            if (!res.ok) throw new Error("bad response");
            return res.json();
        })
        .then(function (data) {
            showToast(title + " added to cart");

            var badge = document.getElementById("cart-badge");
            if (badge) {
                badge.textContent = data.cart_count;
                badge.style.display = data.cart_count > 0 ? "" : "none";
            }
        })
        .catch(function (err) {
            console.error(err);
            showToast("Could not add to cart");
        });
});

document.addEventListener("DOMContentLoaded", function () {
    var form  = document.getElementById("search-form");
    var input = document.getElementById("search-input");
    var btn   = document.getElementById("search-btn");
    if (!form || !input || !btn) return;

    btn.addEventListener("click", function () {
        if (!form.classList.contains("open")) {
            // box thurakkuka
            form.classList.add("open");
            input.focus();
        } else if (input.value.trim() !== "") {
            // box thurannittundu, text und: search submit
            form.submit();
        } else {
            // text illenkil adakkuka
            form.classList.remove("open");
        }
    });

    // Enter press cheythaal form thanne submit aakum.
    // Purathu click cheythaal box adakkuka
    document.addEventListener("click", function (e) {
        if (!form.contains(e.target) && input.value.trim() === "") {
            form.classList.remove("open");
        }
    });
});


