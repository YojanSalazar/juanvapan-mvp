document.addEventListener('DOMContentLoaded', async function() {
    const valid = await validateToken();
    if (!valid) return;

    const user = getUserInfo();
    if (user) {
        document.getElementById('user-display').textContent = user.username + ' (' + user.rol + ')';
    }

    let products = [];
    let cart = [];

    const productsTableBody = document.getElementById('products-table');
    const cartItemsDiv = document.getElementById('cart-items');
    const cartTotalSpan = document.getElementById('cart-total');
    const completeSaleBtn = document.getElementById('complete-sale');

    async function loadProducts() {
        const result = await apiFetch('/api/productos', {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });

        if (result.success) {
            products = result.data;
            renderProducts();
        } else {
            productsTableBody.innerHTML = '<tr><td colspan="6">Error al cargar productos</td></tr>';
        }
    }

    function renderProducts() {
        productsTableBody.innerHTML = '';

        if (products.length === 0) {
            productsTableBody.innerHTML = '<tr><td colspan="6">No hay productos disponibles</td></tr>';
            return;
        }

        products.forEach(function(product) {
            const tr = document.createElement('tr');

            const tdNombre = document.createElement('td');
            tdNombre.textContent = product.nombre;
            tr.appendChild(tdNombre);

            const tdCategoria = document.createElement('td');
            tdCategoria.textContent = product.categoria;
            tr.appendChild(tdCategoria);

            const tdPrecio = document.createElement('td');
            tdPrecio.textContent = '$' + parseFloat(product.precio).toFixed(2);
            tr.appendChild(tdPrecio);

            const tdStock = document.createElement('td');
            tdStock.textContent = product.stock;
            if (product.stock < 10) {
                tdStock.className = 'stock-low';
            } else {
                tdStock.className = 'stock-ok';
            }
            tr.appendChild(tdStock);

            const tdCantidad = document.createElement('td');
            const qtyInput = document.createElement('input');
            qtyInput.type = 'number';
            qtyInput.min = '1';
            qtyInput.max = String(product.stock);
            qtyInput.value = '1';
            qtyInput.className = 'qty-input';
            qtyInput.id = 'qty-' + product.id;
            tdCantidad.appendChild(qtyInput);
            tr.appendChild(tdCantidad);

            const tdAccion = document.createElement('td');
            const addBtn = document.createElement('button');
            addBtn.textContent = 'Agregar';
            addBtn.className = 'btn';
            addBtn.disabled = product.stock <= 0;
            addBtn.addEventListener('click', function() {
                addToCart(product);
            });
            tdAccion.appendChild(addBtn);
            tr.appendChild(tdAccion);

            productsTableBody.appendChild(tr);
        });
    }

    function addToCart(product) {
        const qtyInput = document.getElementById('qty-' + product.id);
        const quantity = parseInt(qtyInput.value);

        if (isNaN(quantity) || quantity <= 0) {
            alert('Ingrese una cantidad válida');
            return;
        }

        if (quantity > product.stock) {
            alert('La cantidad no puede superar el stock disponible (' + product.stock + ')');
            return;
        }

        const existingIndex = cart.findIndex(function(item) {
            return item.producto_id === product.id;
        });

        if (existingIndex >= 0) {
            const newQty = cart[existingIndex].cantidad + quantity;
            if (newQty > product.stock) {
                alert('La cantidad total en el carrito (' + newQty + ') supera el stock disponible (' + product.stock + ')');
                return;
            }
            cart[existingIndex].cantidad = newQty;
            cart[existingIndex].subtotal = parseFloat((newQty * cart[existingIndex].precio).toFixed(2));
        } else {
            cart.push({
                producto_id: product.id,
                nombre: product.nombre,
                precio: parseFloat(product.precio),
                cantidad: quantity,
                subtotal: parseFloat((quantity * parseFloat(product.precio)).toFixed(2))
            });
        }

        qtyInput.value = '1';
        renderCart();
    }

    function removeFromCart(index) {
        cart.splice(index, 1);
        renderCart();
    }

    function renderCart() {
        cartItemsDiv.innerHTML = '';

        if (cart.length === 0) {
            cartItemsDiv.innerHTML = '<p style="color:#666;text-align:center;">Carrito vacío</p>';
            cartTotalSpan.textContent = '0.00';
            return;
        }

        cart.forEach(function(item, index) {
            const cartItemDiv = document.createElement('div');
            cartItemDiv.className = 'cart-item';

            const infoSpan = document.createElement('span');
            infoSpan.textContent = item.nombre + ' x' + item.cantidad + ' - $' + item.subtotal.toFixed(2);
            cartItemDiv.appendChild(infoSpan);

            const removeBtn = document.createElement('button');
            removeBtn.textContent = 'X';
            removeBtn.className = 'btn btn-danger';
            removeBtn.style.padding = '5px 10px';
            removeBtn.style.fontSize = '12px';
            removeBtn.addEventListener('click', function() {
                removeFromCart(index);
            });
            cartItemDiv.appendChild(removeBtn);

            cartItemsDiv.appendChild(cartItemDiv);
        });

        const total = cart.reduce(function(sum, item) {
            return sum + item.subtotal;
        }, 0);
        cartTotalSpan.textContent = total.toFixed(2);
    }

    completeSaleBtn.addEventListener('click', async function() {
        if (cart.length === 0) {
            alert('El carrito está vacío');
            return;
        }

        const token = getToken();
        const items = cart.map(function(item) {
            return {
                producto_id: item.producto_id,
                cantidad: item.cantidad
            };
        });

        const result = await apiFetch('/api/ventas', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                token: token,
                items: items
            })
        });

        if (result.success) {
            alert('Venta completada!\nID: ' + result.venta_id + '\nTotal: $' + parseFloat(result.total).toFixed(2));
            cart = [];
            renderCart();
            await loadProducts();
        } else {
            alert('Error al completar venta: ' + (result.message || 'Error desconocido'));
        }
    });

    renderCart();
    await loadProducts();
});
