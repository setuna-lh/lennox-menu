/**
 * 智能点餐 - 顾客端 JavaScript
 * 功能：菜单浏览、AI推荐、购物车、下单
 */

// ========== 全局状态 ==========
let allDishes = [];
let cart = {};           // { dishId: { ...dish, quantity } }
let currentFortune = null;
let selectedMood = '';
let selectedTaste = '';

// ========== 初始化 ==========
document.addEventListener('DOMContentLoaded', () => {
    loadDishes();
    loadOptions();
    drawFortune();
});

// ========== 数据加载 ==========

async function loadDishes() {
    try {
        const res = await fetch('/api/dishes');
        allDishes = await res.json();
        renderCategories();
        renderDishes(allDishes);
    } catch (e) {
        document.getElementById('dishList').innerHTML = '<div class="loading">❌ 加载失败，请刷新</div>';
    }
}

async function loadOptions() {
    try {
        const res = await fetch('/api/options');
        const opts = await res.json();
        renderTagGrid('moodSelector', opts.moods, 'mood', 'emoji');
        renderTagGrid('tasteSelector', opts.tastes.map(t => ({ key: t, label: t, emoji: '' })), 'taste', null);
    } catch (e) {
        console.error('加载选项失败', e);
    }
}

// ========== 分类渲染 ==========

function renderCategories() {
    const cats = [...new Set(allDishes.map(d => d.category))];
    const tabs = document.getElementById('categoryTabs');
    tabs.innerHTML = `<span class="cat-tab active" onclick="filterByCategory('all')">全部</span>` +
        cats.map(c => `<span class="cat-tab" onclick="filterByCategory('${c}')">${c}</span>`).join('');
}

function filterByCategory(cat) {
    document.querySelectorAll('.cat-tab').forEach(t => t.classList.remove('active'));
    event.target.classList.add('active');
    const filtered = cat === 'all' ? allDishes : allDishes.filter(d => d.category === cat);
    renderDishes(filtered);
}

// ========== 菜品渲染 ==========

function renderDishes(dishes) {
    const list = document.getElementById('dishList');
    if (!dishes.length) {
        list.innerHTML = '<div class="loading">🍽️ 暂无匹配菜品</div>';
        return;
    }
    list.innerHTML = dishes.map(d => {
        const qty = cart[d.id]?.quantity || 0;
        return `
            <div class="dish-card ${qty > 0 ? 'selected' : ''}" onclick="toggleDish(${d.id})">
                <div class="dish-emoji">${d.image_emoji}</div>
                <div class="dish-info">
                    <div class="dish-name">${d.name}</div>
                    <div class="dish-desc">${d.description || ''}</div>
                    <div class="dish-tags">${(d.tags || []).map(t => `<span class="dish-tag">${t}</span>`).join('')}</div>
                </div>
                <div class="dish-price">¥${d.price}</div>
                <div class="dish-qty" onclick="event.stopPropagation()">
                    ${qty > 0 ? `
                        <button class="qty-btn" onclick="changeQty(event, ${d.id}, -1)">−</button>
                        <span class="qty-num">${qty}</span>
                    ` : ''}
                    <button class="qty-btn" onclick="changeQty(event, ${d.id}, 1)">+</button>
                </div>
            </div>`;
    }).join('');
}

// ========== 购物车操作 ==========

function toggleDish(id) {
    if (cart[id]) {
        delete cart[id];
    } else {
        const dish = allDishes.find(d => d.id === id);
        if (dish) cart[id] = { ...dish, quantity: 1 };
    }
    renderDishes(allDishes);
    renderCart();
}

function changeQty(e, id, delta) {
    e.stopPropagation();
    if (!cart[id]) {
        const dish = allDishes.find(d => d.id === id);
        if (dish) cart[id] = { ...dish, quantity: 0 };
    }
    cart[id].quantity += delta;
    if (cart[id].quantity <= 0) {
        delete cart[id];
    }
    renderDishes(allDishes);
    renderCart();
}

function renderCart() {
    const items = Object.values(cart);
    const container = document.getElementById('cartItems');
    const footer = document.getElementById('cartFooter');

    if (!items.length) {
        container.innerHTML = '<div class="cart-empty">还没有点餐哦~<br>点击菜品添加吧！</div>';
        footer.style.display = 'none';
        return;
    }

    footer.style.display = 'block';
    const total = items.reduce((s, i) => s + i.price * i.quantity, 0);
    document.getElementById('cartTotal').textContent = `¥${total.toFixed(2)}`;

    container.innerHTML = items.map(i => `
        <div class="cart-item">
            <span class="cart-item-emoji">${i.image_emoji}</span>
            <span class="cart-item-name">${i.name} x${i.quantity}</span>
            <span class="cart-item-price">¥${(i.price * i.quantity).toFixed(2)}</span>
            <span class="cart-item-del" onclick="deleteCartItem(${i.id})">×</span>
        </div>
    `).join('');
}

function deleteCartItem(id) {
    delete cart[id];
    renderDishes(allDishes);
    renderCart();
}

function clearCart() {
    cart = {};
    renderDishes(allDishes);
    renderCart();
}

// ========== 运势 ==========

async function drawFortune() {
    try {
        // 本地随机 + 服务端同步
        const fortunes = [
            { level: '大吉', emoji: '🌟', text: '今日运势极佳！做什么都顺风顺水~', lucky_cat: '海鲜', multiplier: 1.5 },
            { level: '吉', emoji: '✨', text: '运势不错，适合与好友聚餐分享美食。', lucky_cat: '火锅', multiplier: 1.3 },
            { level: '中吉', emoji: '🍀', text: '稳中有进，美食会给你带来惊喜。', lucky_cat: '荤菜', multiplier: 1.2 },
            { level: '小吉', emoji: '🌈', text: '平淡中见真味，简单一餐也很幸福。', lucky_cat: '轻食', multiplier: 1.1 },
            { level: '末吉', emoji: '☁️', text: '略有不顺？来份甜品给自己打气！', lucky_cat: '甜品', multiplier: 1.0 },
            { level: '凶', emoji: '🌧️', text: '今日宜宅、宜吃火锅驱霉运！', lucky_cat: '火锅', multiplier: 1.4 },
            { level: '大凶', emoji: '⚡', text: '能量不足！急需高热量美食补充元气！', lucky_cat: '荤菜', multiplier: 1.6 },
        ];
        const weights = [0.12, 0.15, 0.18, 0.15, 0.15, 0.15, 0.10];
        const totalW = weights.reduce((a, b) => a + b, 0);
        let r = Math.random() * totalW;
        let idx = 0;
        for (let i = 0; i < weights.length; i++) {
            r -= weights[i];
            if (r <= 0) { idx = i; break; }
        }
        currentFortune = fortunes[idx];
        document.getElementById('fortuneEmoji').textContent = currentFortune.emoji;
        document.getElementById('fortuneLevel').textContent = currentFortune.level;
        document.getElementById('fortuneText').textContent = currentFortune.text;
    } catch (e) {
        console.error('运势抽签失败', e);
    }
}

// ========== 心情/口味选择器 ==========

function renderTagGrid(containerId, options, type, emojiKey) {
    const container = document.getElementById(containerId);
    container.innerHTML = options.map(o => {
        const key = o.key || o;
        const emoji = emojiKey ? o[emojiKey] : '';
        return `<span class="tag-option" data-key="${key}" onclick="selectOption('${type}', '${key}', this)">
            ${emoji} ${o.label || o}
        </span>`;
    }).join('');
}

function selectOption(type, key, el) {
    el.parentElement.querySelectorAll('.tag-option').forEach(t => t.classList.remove('active'));
    el.classList.add('active');
    if (type === 'mood') selectedMood = key;
    if (type === 'taste') selectedTaste = key;
}

// ========== AI 推荐 ==========

async function getRecommendation() {
    if (!selectedMood) {
        alert('请先选择当前心情哦~');
        return;
    }

    const resultDiv = document.getElementById('aiResult');
    resultDiv.classList.add('show');

    const listDiv = document.getElementById('aiRecommendList');
    listDiv.innerHTML = '<div class="loading">🤖 AI 正在分析你的偏好...</div>';

    try {
        const res = await fetch('/api/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                mood: selectedMood,
                taste: selectedTaste || '什么都行',
                fortune: currentFortune,
            }),
        });
        const data = await res.json();
        currentFortune = data.fortune;

        // 更新运势显示
        document.getElementById('fortuneEmoji').textContent = data.fortune.emoji;
        document.getElementById('fortuneLevel').textContent = data.fortune.level;
        document.getElementById('fortuneText').textContent = data.fortune.text;

        document.getElementById('aiMoodMsg').textContent = `💬 ${data.mood_message}`;

        listDiv.innerHTML = data.recommendations.map(d => `
            <div class="dish-card" onclick="toggleDish(${d.id})">
                <div class="dish-emoji">${d.image_emoji}</div>
                <div class="dish-info">
                    <div class="dish-name">${d.name}</div>
                    <div class="dish-tags">${(d.tags || []).map(t => `<span class="dish-tag">${t}</span>`).join('')}</div>
                    <div class="ai-reason">🎯 ${d.ai_reason}</div>
                </div>
                <div class="dish-price">¥${d.price}</div>
                <button class="qty-btn" onclick="event.stopPropagation(); changeQty(event, ${d.id}, 1)">+</button>
            </div>
        `).join('');
    } catch (e) {
        listDiv.innerHTML = '<div class="loading">❌ AI 推荐失败，请重试</div>';
    }
}

// ========== 搜索 ==========

function filterDishes() {
    const q = document.getElementById('searchInput').value.toLowerCase();
    const filtered = allDishes.filter(d =>
        d.name.toLowerCase().includes(q) ||
        (d.tags || []).some(t => t.toLowerCase().includes(q)) ||
        d.category.toLowerCase().includes(q)
    );
    renderDishes(filtered);
}

// ========== 下单 ==========

async function submitOrder() {
    const items = Object.values(cart);
    if (!items.length) {
        alert('请先选择菜品');
        return;
    }

    try {
        const res = await fetch('/api/order', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                items: items.map(i => ({ id: i.id, name: i.name, price: i.price, quantity: i.quantity })),
                mood: selectedMood,
                taste: selectedTaste,
                fortune: currentFortune?.level || '',
            }),
        });
        const data = await res.json();

        document.getElementById('modalMsg').textContent =
            `订单号 #${data.order_id}，共 ¥${data.total_price}，厨房正在准备中！`;
        document.getElementById('orderModal').classList.remove('hidden');

        // 清空购物车
        cart = {};
        renderDishes(allDishes);
        renderCart();
    } catch (e) {
        alert('下单失败，请重试');
    }
}

function closeModal() {
    document.getElementById('orderModal').classList.add('hidden');
}
