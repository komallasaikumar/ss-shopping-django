// const bar=document.getElementById('bar');
// const nav=document.getElementById('navbar')
// const close=document.getElementById('close')

// if(bar){
//     bar.addEventListener('click',()=>{ nav.classList.add('active');})
// }
// if(close){
//     close.addEventListener('click',()=>{ nav.classList.remove('active');})
// }





// ==========================================
// SS SHOPPING - MAIN JAVASCRIPT
// ==========================================


// ==========================================
// 1. MOBILE MENU
// ==========================================

const bar = document.getElementById("bar");
const nav = document.getElementById("navbar");
const close = document.getElementById("close");

if (bar) {
    bar.addEventListener("click", () => {
        nav.classList.add("active");
    });
}

if (close) {
    close.addEventListener("click", () => {
        nav.classList.remove("active");
    });
}


// ==========================================
// 2. BACKEND URL
// ==========================================

const API_URL = "http://127.0.0.1:5000/api";


// ==========================================
// 3. GET PRODUCTS FROM MYSQL
// ==========================================

async function loadProducts() {

    try {

        const response = await fetch(`${API_URL}/products`);

        if (!response.ok) {
            throw new Error("Unable to get products");
        }

        const products = await response.json();

        console.log("Products from MySQL:", products);

        displayProducts(products);

    } catch (error) {

        console.error("Error:", error);

    }
}


// ==========================================
// 4. DISPLAY PRODUCTS ON SHOP PAGE
// ==========================================

function displayProducts(products) {

    const productContainer = document.querySelector(".pro-container");

    if (!productContainer) {
        return;
    }

    productContainer.innerHTML = "";

    products.forEach(product => {

        const productHTML = `
        
        <div class="pro">

            <img src="/static/${product.image}" alt="${product.name}">

            <div class="des">

                <span>${product.brand || "SS Shopping"}</span>

                <h5>${product.name}</h5>

                <div class="star">
                    <i class="fas fa-star"></i>
                    <i class="fas fa-star"></i>
                    <i class="fas fa-star"></i>
                    <i class="fas fa-star"></i>
                    <i class="fas fa-star"></i>
                </div>

                <h4>$${product.price}</h4>

            </div>

            <a href="#" onclick="addToCart(${product.id}); return false;">
                <i class="fal fa-shopping-cart cart"></i>
            </a>

        </div>
        
        `;

        productContainer.innerHTML += productHTML;

    });
}


// ==========================================
// 5. ADD PRODUCT TO CART
// ==========================================

async function addToCart(productId) {

    try {

        const response = await fetch(`${API_URL}/products/${productId}`);

        const product = await response.json();

        let cart = JSON.parse(localStorage.getItem("cart")) || [];

        const existingProduct = cart.find(
            item => item.product_id === product.id
        );

        if (existingProduct) {

            existingProduct.quantity += 1;

        } else {

            cart.push({
                product_id: product.id,
                name: product.name,
                price: Number(product.price),
                image: product.image,
                quantity: 1
            });

        }

        localStorage.setItem("cart", JSON.stringify(cart));

        alert("Product added to cart!");

    } catch (error) {

        console.error("Error adding product:", error);

    }
}


// ==========================================
// 6. LOAD CART
// ==========================================

function loadCart() {

    const cartBody = document.getElementById("cart-body");

    if (!cartBody) {
        return;
    }

    let cart = JSON.parse(localStorage.getItem("cart")) || [];

    cartBody.innerHTML = "";

    let total = 0;

    cart.forEach((item, index) => {

        const subtotal = item.price * item.quantity;

        total += subtotal;

        cartBody.innerHTML += `

        <tr>

            <td>
                <button onclick="removeFromCart(${index})">
                    Remove
                </button>
            </td>

            <td>
                <img src="${item.image}" width="70">
            </td>

            <td>
                ${item.name}
            </td>

            <td>
                $${item.price}
            </td>

            <td>

                <button onclick="decreaseQuantity(${index})">
                    -
                </button>

                ${item.quantity}

                <button onclick="increaseQuantity(${index})">
                    +
                </button>

            </td>

            <td>
                $${subtotal.toFixed(2)}
            </td>

        </tr>

        `;

    });

    const cartTotal = document.getElementById("cart-total");

    if (cartTotal) {
        cartTotal.innerText = `$${total.toFixed(2)}`;
    }

}


// ==========================================
// 7. INCREASE QUANTITY
// ==========================================

function increaseQuantity(index) {

    let cart = JSON.parse(localStorage.getItem("cart")) || [];

    cart[index].quantity += 1;

    localStorage.setItem("cart", JSON.stringify(cart));

    loadCart();
}


// ==========================================
// 8. DECREASE QUANTITY
// ==========================================

function decreaseQuantity(index) {

    let cart = JSON.parse(localStorage.getItem("cart")) || [];

    if (cart[index].quantity > 1) {

        cart[index].quantity -= 1;

    } else {

        cart.splice(index, 1);

    }

    localStorage.setItem("cart", JSON.stringify(cart));

    loadCart();
}


// ==========================================
// 9. REMOVE PRODUCT
// ==========================================

function removeFromCart(index) {

    let cart = JSON.parse(localStorage.getItem("cart")) || [];

    cart.splice(index, 1);

    localStorage.setItem("cart", JSON.stringify(cart));

    loadCart();
}


// ==========================================
// 10. NEWSLETTER
// ==========================================

async function subscribeNewsletter(email) {

    try {

        const response = await fetch(`${API_URL}/newsletter`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                email: email
            })

        });

        const result = await response.json();

        alert(result.message);

    } catch (error) {

        console.error("Newsletter error:", error);

    }

}


// ==========================================
// 11. PAGE LOAD
// ==========================================

document.addEventListener("DOMContentLoaded", () => {

    // Load products from MySQL
    loadProducts();

    // Load cart
    loadCart();

});