document.addEventListener("DOMContentLoaded", function () {
    const welcomeScreen = document.getElementById("welcome-screen");
    const enterButton = document.getElementById("enter-site");

    if (enterButton && welcomeScreen) {
        enterButton.addEventListener("click", function () {
            welcomeScreen.classList.add("hide-welcome");

            setTimeout(function () {
                welcomeScreen.style.display = "none";
            }, 700);
        });
    }

    updateCart();
});

let cart = [];

function addToCart(name, price) {
    const item = cart.find(food => food.name === name);

    if (item) {
        item.quantity++;
    } else {
        cart.push({ name: name, price: price, quantity: 1 });
    }

    updateCart();
}

function updateCart() {
    const cartItems = document.getElementById("cart-items");
    const cartCount = document.getElementById("cart-count");
    const cartTotal = document.getElementById("cart-total");

    if (!cartItems || !cartCount || !cartTotal) return;

    let total = 0;
    let count = 0;

    cartItems.innerHTML = "";

    if (cart.length === 0) {
        cartItems.innerHTML = '<p class="empty-cart">Your cart is empty!</p>';
    }

    cart.forEach((item, index) => {
        total += item.price * item.quantity;
        count += item.quantity;

        cartItems.innerHTML += `
            <div class="cart-item">
                <div class="cart-food-details">
                    <h3>${item.name}</h3>
                    <p>₹${item.price} × ${item.quantity}</p>
                </div>

                <div class="cart-controls">
                    <button onclick="changeQuantity(${index}, -1)">−</button>
                    <span>${item.quantity}</span>
                    <button onclick="changeQuantity(${index}, 1)">+</button>
                    <button onclick="removeItem(${index})">🗑️</button>
                </div>
            </div>
        `;
    });

    cartCount.textContent = count;
    cartTotal.textContent = total;
}

function changeQuantity(index, change) {
    if (!cart[index]) return;

    cart[index].quantity += change;

    if (cart[index].quantity <= 0) {
        cart.splice(index, 1);
    }

    updateCart();
}

function removeItem(index) {
    cart.splice(index, 1);
    updateCart();
}

function toggleCart() {
    document.getElementById("cart-panel").classList.toggle("active");
    document.getElementById("cart-overlay").classList.toggle("active");
}
function checkout() {
    if (cart.length === 0) {
        alert("Please add food items first!");
        return;
    }

    const name = document.getElementById("customer-name").value.trim();
    const phone = document.getElementById("customer-phone").value.trim();
    const address = document.getElementById("customer-address").value.trim();

    if (!name || !phone || !address) {
        alert("Please fill all delivery details!");
        return;
    }

    if (!/^[0-9]{10}$/.test(phone)) {
        alert("Enter a valid 10-digit mobile number!");
        return;
    }

    let total = 0;
    let message = "🍽️ TASTY TOWN ORDER\n\n";

    message += "Name: " + name + "\n";
    message += "Phone: " + phone + "\n";
    message += "Address: " + address + "\n\n";
    message += "ORDER DETAILS:\n";

    cart.forEach(item => {
        message += item.name + " x " + item.quantity +
            " = ₹" + (item.price * item.quantity) + "\n";
        total += item.price * item.quantity;
    });

    message += "\nTotal Bill: ₹" + total;

    const url = "https://wa.me/917459941349?text=" +
        encodeURIComponent(message);

    window.open(url, "_blank");
}
