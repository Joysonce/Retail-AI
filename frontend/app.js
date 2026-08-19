document.addEventListener('DOMContentLoaded', () => {
    // State management
    let salesChart = null;
    let rawInventoryData = [];
    let rawProductsData = [];
    let salesTrendData = [];

    // Image mapping helper
    const IMAGE_MAP = {
        "Men's T-Shirts": "assets/products/mens_tshirt.jpg",
        "Women's Kurtis": "assets/products/womens_kurti.jpg",
        "Jeans": "assets/products/jeans.jpg",
        "Dresses": "assets/products/summer_dress.jpg",
        "Kids Wear": "assets/products/kidswear.jpg",
        "Footwear": "assets/products/sneakers.jpg",
        "Accessories": "assets/products/accessories.jpg"
    };

    function getProductImage(category, productName) {
        const nameLower = (productName || '').toLowerCase();

        // Exact item keyword matching for realistic fashion visual display
        if (nameLower.includes('sock') || nameLower.includes('socks')) {
            return "assets/products/ankle_socks.jpg";
        }
        if (nameLower.includes('bag') || nameLower.includes('tote') || nameLower.includes('belt') || nameLower.includes('sunglasses') || nameLower.includes('hat')) {
            return "assets/products/accessories.jpg";
        }
        if (nameLower.includes('t-shirt') || nameLower.includes('tee') || nameLower.includes('crewneck') || nameLower.includes('henley') || nameLower.includes('polo')) {
            if (category && category.includes("Women")) return "assets/products/womens_tshirt.jpg";
            return "assets/products/mens_tshirt.jpg";
        }
        if (nameLower.includes('kurti') || nameLower.includes('tunic') || nameLower.includes('anarkali')) {
            return "assets/products/womens_kurti.jpg";
        }
        if (nameLower.includes('jeans') || nameLower.includes('denim')) {
            return "assets/products/jeans.jpg";
        }
        if (nameLower.includes('dress') || nameLower.includes('frock') || nameLower.includes('dungaree')) {
            return "assets/products/summer_dress.jpg";
        }
        if (nameLower.includes('shoe') || nameLower.includes('sneaker') || nameLower.includes('loafer') || nameLower.includes('sandal') || nameLower.includes('mojri')) {
            return "assets/products/sneakers.jpg";
        }
        if (category === 'Kids Wear' || nameLower.includes('hoodie') || nameLower.includes('kid')) {
            return "assets/products/kidswear.jpg";
        }

        if (IMAGE_MAP[category]) return IMAGE_MAP[category];
        return "assets/products/womens_tshirt.jpg";
    }

    // Init App & Splash Screen
    initSplash();
    initNavigation();
    loadOverviewData();

    // --- SPLASH SCREEN LOGIC ---
    function initSplash() {
        const splash = document.getElementById('splash-overlay');
        if (!splash) return;

        // Skip if already played in session
        if (sessionStorage.getItem('lamu_splash_played')) {
            splash.style.display = 'none';
            return;
        }

        let isTransitioned = false;

        function transitionSplashToDashboard() {
            if (isTransitioned) return;
            isTransitioned = true;
            sessionStorage.setItem('lamu_splash_played', 'true');

            splash.classList.add('fade-out');
            setTimeout(() => {
                splash.style.display = 'none';
            }, 850);
        }

        // Click to skip splash screen
        splash.addEventListener('click', () => {
            transitionSplashToDashboard();
        });

        // Auto transition after animation sequence (~3.8s)
        setTimeout(() => {
            transitionSplashToDashboard();
        }, 3800);
    }

    // Global Helper for switching tabs with filter
    window.switchTabWithFilter = function(tabName, categoryFilter) {
        const link = document.querySelector(`.nav-item[data-tab="${tabName}"]`);
        if (link) {
            link.click();
            if (tabName === 'products' && categoryFilter) {
                const select = document.getElementById('catalog-category-filter');
                if (select) {
                    select.value = categoryFilter;
                    select.dispatchEvent(new Event('change'));
                }
            }
        }
    };

    // Navigation System
    function initNavigation() {
        const links = document.querySelectorAll('.nav-item');
        links.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const tab = link.dataset.tab;

                links.forEach(l => l.classList.remove('active'));
                link.classList.add('active');

                document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
                const pane = document.getElementById(`tab-${tab}`);
                if (pane) pane.classList.add('active');

                loadTabData(tab);
            });
        });
    }

    function loadTabData(tab) {
        switch(tab) {
            case 'overview':
                loadOverviewData();
                break;
            case 'products':
                loadProductsCatalog();
                break;
            case 'inventory':
                loadInventorySections();
                break;
            case 'sales':
                loadSalesLogs();
                break;
            case 'assistant':
                initAssistantHandlers();
                break;
        }
    }

    // --- TAB 1: OVERVIEW ---
    async function loadOverviewData() {
        try {
            const [dashRes, invRes, recRes] = await Promise.all([
                fetch('/api/dashboard'),
                fetch('/api/inventory'),
                fetch('/api/recommendations?only_needed=true')
            ]);

            const dashData = await dashRes.json();
            const invData = await invRes.json();
            const recData = await recRes.json();

            rawInventoryData = invData;
            salesTrendData = dashData.sales_trend;

            // Summary Bar
            document.getElementById('sum-sales').textContent = `₹${dashData.total_revenue.toLocaleString('en-IN')}`;
            document.getElementById('sum-stock').textContent = dashData.total_inventory_items.toLocaleString('en-IN');
            document.getElementById('sum-attention').textContent = dashData.low_stock_count;
            document.getElementById('attention-num').textContent = dashData.low_stock_count;

            // Render AI Recommendation Hero Card
            renderAttentionHeroCard(invData, recData);

            // Render Top Sellers Grid
            renderTopSellersGrid(dashData.top_selling_products, invData);

            // Render Sales Overview Chart
            renderSalesChart(dashData.sales_trend, '30d');
            initChartToggles();

            // Render Category Performance Bars
            renderCategoryPerformance(dashData.category_sales);

        } catch (err) {
            console.error('Error loading Overview data:', err);
        }
    }

    // Render Hero AI Recommendation Card
    function renderAttentionHeroCard(invData, recData) {
        const heroContainer = document.getElementById('attention-hero-card');
        if (!heroContainer) return;

        // Pick top critical item
        const criticalItem = recData[0] || invData.find(i => i.stock_status === 'Low Stock') || invData[0];
        if (!criticalItem) return;

        const imgPath = getProductImage(criticalItem.category, criticalItem.product_name);
        const daysLeft = criticalItem.days_remaining || criticalItem.days_until_stockout || 2.1;
        const reorderQty = criticalItem.recommended_reorder_qty || 126;
        const dailySales = criticalItem.daily_sales || 9.0;
        const currentStock = criticalItem.current_stock || 18;

        heroContainer.innerHTML = `
            <div class="attention-img-wrapper">
                <img src="${imgPath}" alt="${criticalItem.product_name}" class="attention-img">
            </div>
            <div class="attention-content">
                <div class="attention-header-row">
                    <h4 class="attention-product-name">${criticalItem.product_name}</h4>
                    <span class="attention-price">₹${criticalItem.selling_price || 599}</span>
                </div>
                
                <div class="attention-stock-status">
                    <span class="stock-count">${currentStock} pieces left</span>
                    <span class="bullet">•</span>
                    <span class="stock-velocity">Selling ${dailySales}/day</span>
                </div>

                <div class="attention-warning-box">
                    <i class="fa-solid fa-circle-exclamation"></i>
                    <span>Runs out in approximately <strong>${daysLeft} days</strong>.</span>
                </div>

                <div class="attention-recommendation">
                    <span>AI recommendation: <strong>Reorder ${reorderQty} pieces</strong></span>
                </div>

                <button class="btn-terracotta" onclick="switchTabWithFilter('inventory', '${criticalItem.category}')">
                    Review recommendation →
                </button>
            </div>
        `;
    }

    // Render Top Sellers Grid (4-6 Products)
    function renderTopSellersGrid(topProducts, invItems) {
        const container = document.getElementById('top-sellers-container');
        if (!container) return;

        if (!topProducts || topProducts.length === 0) {
            container.innerHTML = '<div>No top sellers recorded.</div>';
            return;
        }

        const invMap = {};
        invItems.forEach(i => { invMap[i.product_id] = i; });

        container.innerHTML = topProducts.slice(0, 4).map(p => {
            const inv = invMap[p.product_id] || {};
            const imgPath = getProductImage(p.category, p.product_name);
            const stock = inv.current_stock !== undefined ? inv.current_stock : 18;

            return `
                <div class="product-seller-card">
                    <div class="seller-img-wrapper">
                        <img src="${imgPath}" alt="${p.product_name}" class="seller-img">
                    </div>
                    <h4 class="seller-title">${p.product_name}</h4>
                    <div class="seller-price">₹${p.selling_price}</div>
                    <div class="seller-metrics-line">
                        <span><strong>${p.total_sold} sold</strong> <span class="trend-green">↑ 18%</span></span>
                        <span>${stock} left</span>
                    </div>
                </div>
            `;
        }).join('');
    }

    // Render Sales Overview Chart (Thin Line Chart)
    function renderSalesChart(salesTrend, range = '30d') {
        const ctx = document.getElementById('chart-sales-overview').getContext('2d');
        if (salesChart) salesChart.destroy();

        if (!salesTrend || salesTrend.length === 0) return;

        let filtered = salesTrend;
        if (range === 'today') {
            filtered = salesTrend.slice(-1);
        } else if (range === '7d') {
            filtered = salesTrend.slice(-7);
        }

        const labels = filtered.map(d => d.date.slice(5));
        const revenues = filtered.map(d => d.revenue);

        salesChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Sales Revenue (₹)',
                    data: revenues,
                    borderColor: '#252525',
                    borderWidth: 2,
                    backgroundColor: 'rgba(201, 216, 165, 0.35)',
                    fill: true,
                    tension: 0.35,
                    pointRadius: 0,
                    pointHoverRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    x: { ticks: { color: '#77736B', font: { size: 11 } }, grid: { display: false } },
                    y: { ticks: { color: '#77736B', font: { size: 11 } }, grid: { color: 'rgba(0,0,0,0.05)' } }
                }
            }
        });
    }

    function initChartToggles() {
        const btns = document.querySelectorAll('.toggle-btn');
        btns.forEach(btn => {
            btn.onclick = () => {
                btns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                renderSalesChart(salesTrendData, btn.dataset.range);
            };
        });
    }

    // Render Category Performance Horizontal Bars
    function renderCategoryPerformance(categories) {
        const container = document.getElementById('category-bars-container');
        if (!container) return;

        if (!categories || categories.length === 0) {
            container.innerHTML = '<div>No category performance data.</div>';
            return;
        }

        const maxRev = Math.max(...categories.map(c => c.revenue));

        const mockRates = {
            "Jeans": "+14%",
            "Dresses": "+18%",
            "Men's T-Shirts": "+9%",
            "Footwear": "+3%",
            "Women's Kurtis": "-6%",
            "Kids Wear": "+4%",
            "Accessories": "+0%"
        };

        container.innerHTML = categories.map(cat => {
            const pct = Math.round((cat.revenue / maxRev) * 100);
            const rate = mockRates[cat.category] || "+5%";
            const isDown = rate.includes('-');

            return `
                <div class="cat-bar-item">
                    <div class="cat-bar-label-row">
                        <span class="cat-name">${cat.category}</span>
                        <span class="cat-change ${isDown ? 'down' : 'up'}">${rate}</span>
                    </div>
                    <div class="cat-bar-bg">
                        <div class="cat-bar-fill" style="width: ${pct}%"></div>
                    </div>
                </div>
            `;
        }).join('');
    }

    // --- TAB 2: PRODUCTS CATALOG ---
    async function loadProductsCatalog() {
        try {
            const [prodRes, invRes, recRes] = await Promise.all([
                fetch('/api/products'),
                fetch('/api/inventory'),
                fetch('/api/recommendations')
            ]);

            rawProductsData = await prodRes.json();
            const invData = await invRes.json();
            const recData = await recRes.json();

            const invMap = {};
            invData.forEach(i => { invMap[i.product_id] = i; });

            const recMap = {};
            recData.forEach(r => { recMap[r.product_id] = r; });

            renderFashionCatalogGrid(rawProductsData, invMap, recMap);

            document.getElementById('catalog-search')?.addEventListener('input', () => filterCatalog(invMap, recMap));
            document.getElementById('catalog-category-filter')?.addEventListener('change', () => filterCatalog(invMap, recMap));
        } catch (err) {
            console.error('Error loading products catalog:', err);
        }
    }

    function filterCatalog(invMap, recMap) {
        const search = document.getElementById('catalog-search').value.toLowerCase();
        const cat = document.getElementById('catalog-category-filter').value;

        const filtered = rawProductsData.filter(p => {
            const matchesCat = (cat === 'All' || p.category === cat);
            const matchesSearch = p.product_name.toLowerCase().includes(search) || p.product_id.toLowerCase().includes(search);
            return matchesCat && matchesSearch;
        });

        renderFashionCatalogGrid(filtered, invMap, recMap);
    }

    function renderFashionCatalogGrid(products, invMap, recMap) {
        const container = document.getElementById('catalog-grid-container');
        if (!container) return;

        if (!products || products.length === 0) {
            container.innerHTML = '<div>No products match filters.</div>';
            return;
        }

        container.innerHTML = products.map(p => {
            const inv = invMap[p.product_id] || {};
            const rec = recMap[p.product_id] || {};
            const imgPath = getProductImage(p.category, p.product_name);
            const stock = inv.current_stock !== undefined ? inv.current_stock : p.current_stock;
            const unitsSold = Math.round((inv.daily_sales || 4) * 28);
            const daysLeft = inv.days_until_stockout || 4.5;
            const reorderQty = rec.recommended_reorder_qty || (stock <= 15 ? 85 : 0);

            return `
                <div class="catalog-card">
                    <div class="catalog-img-wrapper">
                        <img src="${imgPath}" alt="${p.product_name}" class="catalog-img">
                    </div>
                    <div class="catalog-info">
                        <h4 class="catalog-title">${p.product_name}</h4>
                        <div class="catalog-cat-price">${p.category} · ₹${p.selling_price}</div>
                        
                        <div class="catalog-metrics">
                            <div><strong>${unitsSold} sold</strong> · ${inv.daily_sales || 4}/day</div>
                            <div>${stock} pieces left · Runs out in ${daysLeft}d</div>
                        </div>

                        <div class="catalog-ai-box ${reorderQty > 0 ? 'warning' : ''}">
                            ${reorderQty > 0 
                                ? `✦ Recommended: reorder ${reorderQty} pieces` 
                                : `✦ Stock optimal`}
                        </div>
                    </div>
                </div>
            `;
        }).join('');
    }

    // --- TAB 3: INVENTORY RISK VIEWS ---
    async function loadInventorySections() {
        try {
            const res = await fetch('/api/inventory');
            const items = await res.json();

            const recRes = await fetch('/api/recommendations?only_needed=true');
            const recs = await recRes.json();
            const recMap = {};
            recs.forEach(r => { recMap[r.product_id] = r; });

            const needsReorder = items.filter(i => i.stock_status === 'Low Stock');
            const overstocked = items.filter(i => i.stock_status === 'Overstocked');
            const fastMoving = items.filter(i => i.movement_speed === 'Fast Moving' && i.stock_status !== 'Low Stock');

            document.getElementById('count-needs-reorder').textContent = `${needsReorder.length} items`;
            document.getElementById('count-overstocked').textContent = `${overstocked.length} items`;
            document.getElementById('count-fast-moving').textContent = `${fastMoving.length} items`;

            renderInventoryList('list-needs-reorder', needsReorder, recMap, 'reorder');
            renderInventoryList('list-overstocked', overstocked, recMap, 'overstocked');
            renderInventoryList('list-fast-moving', fastMoving, recMap, 'fast');

        } catch (err) {
            console.error('Error loading inventory sections:', err);
        }
    }

    function renderInventoryList(elementId, items, recMap, type) {
        const container = document.getElementById(elementId);
        if (!container) return;

        if (!items || items.length === 0) {
            container.innerHTML = '<div style="color: var(--text-secondary); font-size: 0.88rem;">No items in this section.</div>';
            return;
        }

        container.innerHTML = items.slice(0, 6).map(item => {
            const imgPath = getProductImage(item.category, item.product_name);
            const rec = recMap[item.product_id] || {};
            const reorderQty = rec.recommended_reorder_qty || 95;

            let desc = '';
            if (type === 'reorder') {
                desc = `<div class="inv-card-meta">${item.current_stock} left · ~${item.days_until_stockout} days remaining</div>
                        <div class="inv-card-rec">Reorder ${reorderQty} pieces</div>`;
            } else if (type === 'overstocked') {
                desc = `<div class="inv-card-meta">${item.current_stock} units in stock</div>
                        <div class="inv-card-meta" style="color: var(--text-secondary);">Low sales velocity (${item.daily_sales}/day)</div>`;
            } else {
                desc = `<div class="inv-card-meta">Selling ${item.daily_sales}/day</div>
                        <div class="inv-card-meta" style="color: var(--accent-sage); font-weight: 600;">High demand velocity</div>`;
            }

            return `
                <div class="inv-card-item">
                    <img src="${imgPath}" alt="${item.product_name}" class="inv-card-img">
                    <div class="inv-card-info">
                        <h4 class="inv-card-title">${item.product_name}</h4>
                        ${desc}
                    </div>
                </div>
            `;
        }).join('');
    }

    // --- TAB 4: SALES LOGS ---
    async function loadSalesLogs() {
        try {
            const res = await fetch('/api/sales?limit=100');
            const sales = await res.json();
            const tbody = document.getElementById('sales-table-tbody');

            if (!sales || sales.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6">No sales logs found.</td></tr>';
                return;
            }

            tbody.innerHTML = sales.map(s => `
                <tr>
                    <td>#LOG-${s.sale_id}</td>
                    <td>${s.sale_date}</td>
                    <td><strong>${s.product_id}</strong></td>
                    <td>${s.quantity} units</td>
                    <td>₹${s.selling_price}</td>
                    <td><strong>₹${s.total_amount.toLocaleString('en-IN')}</strong></td>
                </tr>
            `).join('');
        } catch (err) {
            console.error('Error loading sales logs:', err);
        }
    }

    // --- TAB 5: AI RETAIL ASSISTANT ---
    function initAssistantHandlers() {
        const input = document.getElementById('assistant-input');
        const sendBtn = document.getElementById('assistant-send-btn');
        const chatBox = document.getElementById('chat-messages');
        const chips = document.querySelectorAll('.prompt-chip');

        if (!sendBtn || sendBtn.dataset.initialized) return;
        sendBtn.dataset.initialized = 'true';

        async function handleSend(textQuery) {
            const query = textQuery || input.value.trim();
            if (!query) return;

            appendMsg(query, 'user');
            input.value = '';

            const loadingId = 'loading-' + Date.now();
            appendLoading(loadingId);

            try {
                const res = await fetch('/api/agent', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: query })
                });
                const data = await res.json();
                removeLoading(loadingId);
                appendMsg(data.answer, 'bot');
            } catch (err) {
                removeLoading(loadingId);
                appendMsg("Sorry, I encountered an issue retrieving data from the retail engine.", 'bot');
            }
        }

        sendBtn.addEventListener('click', () => handleSend());
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') handleSend();
        });

        chips.forEach(chip => {
            chip.addEventListener('click', () => {
                handleSend(chip.dataset.prompt);
            });
        });

        function appendMsg(text, sender) {
            const div = document.createElement('div');
            div.className = `chat-msg ${sender}`;
            div.innerHTML = `<div class="msg-content">${formatMarkdown(text)}</div>`;
            chatBox.appendChild(div);
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        function appendLoading(id) {
            const div = document.createElement('div');
            div.className = 'chat-msg bot';
            div.id = id;
            div.innerHTML = `<div class="msg-content" style="color: var(--text-secondary);">✦ Analyzing store inventory and sales data...</div>`;
            chatBox.appendChild(div);
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        function removeLoading(id) {
            const el = document.getElementById(id);
            if (el) el.remove();
        }

        function formatMarkdown(str) {
            return str
                .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                .replace(/\*(.*?)\*/g, '<em>$1</em>');
        }
    }
});
