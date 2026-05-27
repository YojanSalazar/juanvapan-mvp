document.addEventListener('DOMContentLoaded', async function() {
    const valid = await validateToken();
    if (!valid) return;

    const user = getUserInfo();
    if (user) {
        document.getElementById('user-display').textContent = user.username + ' (' + user.rol + ')';
    }

    let inventoryData = [];
    let categoriesPopulated = false;

    const inventoryTableBody = document.getElementById('inventory-table');
    const totalProductsEl = document.getElementById('total-products');
    const totalCategoriesEl = document.getElementById('total-categories');
    const lowStockCountEl = document.getElementById('low-stock-count');
    const filterCategoria = document.getElementById('filter-categoria');
    const searchNombre = document.getElementById('search-nombre');

    filterCategoria.addEventListener('change', function() {
        renderInventory();
    });

    searchNombre.addEventListener('input', function() {
        renderInventory();
    });

    async function loadInventory() {
        const result = await apiFetch('/api/inventario', {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });

        if (result.success) {
            inventoryData = result.data;
            updateStats();
            populateCategories();
            renderInventory();
        } else {
            inventoryTableBody.innerHTML = '<tr><td colspan="4">Error al cargar inventario</td></tr>';
        }
    }

    function updateStats() {
        totalProductsEl.textContent = inventoryData.length;

        const categories = [];
        inventoryData.forEach(function(item) {
            if (categories.indexOf(item.categoria) === -1) {
                categories.push(item.categoria);
            }
        });
        totalCategoriesEl.textContent = categories.length;

        let lowStockCount = 0;
        inventoryData.forEach(function(item) {
            if (item.stock < 10) {
                lowStockCount++;
            }
        });
        lowStockCountEl.textContent = lowStockCount;

        if (lowStockCount > 0) {
            lowStockCountEl.style.color = '#D32F2F';
        } else {
            lowStockCountEl.style.color = '#8B6F47';
        }
    }

    function populateCategories() {
        if (categoriesPopulated) return;

        const categories = [];
        inventoryData.forEach(function(item) {
            if (categories.indexOf(item.categoria) === -1) {
                categories.push(item.categoria);
            }
        });

        categories.sort();

        categories.forEach(function(cat) {
            const option = document.createElement('option');
            option.value = cat;
            option.textContent = cat;
            filterCategoria.appendChild(option);
        });

        categoriesPopulated = true;
    }

    function getFilteredData() {
        const selectedCategory = filterCategoria.value;
        const searchText = searchNombre.value.trim().toLowerCase();

        return inventoryData.filter(function(item) {
            let matchCategory = true;
            let matchName = true;

            if (selectedCategory !== '') {
                matchCategory = item.categoria === selectedCategory;
            }

            if (searchText !== '') {
                matchName = item.nombre.toLowerCase().indexOf(searchText) !== -1;
            }

            return matchCategory && matchName;
        });
    }

    function renderInventory() {
        const filtered = getFilteredData();
        inventoryTableBody.innerHTML = '';

        if (filtered.length === 0) {
            inventoryTableBody.innerHTML = '<tr><td colspan="4">No se encontraron productos</td></tr>';
            return;
        }

        filtered.forEach(function(item) {
            const tr = document.createElement('tr');

            const tdNombre = document.createElement('td');
            tdNombre.textContent = item.nombre;
            tr.appendChild(tdNombre);

            const tdCategoria = document.createElement('td');
            tdCategoria.textContent = item.categoria;
            tr.appendChild(tdCategoria);

            const tdPrecio = document.createElement('td');
            tdPrecio.textContent = '$' + parseFloat(item.precio).toFixed(2);
            tr.appendChild(tdPrecio);

            const tdStock = document.createElement('td');
            tdStock.textContent = item.stock;
            if (item.stock < 10) {
                tdStock.className = 'stock-low';
            } else {
                tdStock.className = 'stock-ok';
            }
            tr.appendChild(tdStock);

            inventoryTableBody.appendChild(tr);
        });
    }

    await loadInventory();

    setInterval(async function() {
        const result = await apiFetch('/api/inventario', {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });

        if (result.success) {
            inventoryData = result.data;
            updateStats();
            renderInventory();
        }
    }, 5000);
});
