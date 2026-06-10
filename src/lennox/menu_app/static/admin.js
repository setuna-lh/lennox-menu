/**
 * 智能点餐 - 管理员后台 JavaScript
 * 功能：菜品增删改查、数据统计、订单查看（需登录）
 */

let adminDishes = [];
let isLoggedIn = false;

// ========== 初始化 ==========
document.addEventListener('DOMContentLoaded', () => {
    checkLoginStatus();
});

// ========== 登录/登出 ==========

async function checkLoginStatus() {
    try {
        const res = await fetch('/api/admin/status');
        const data = await res.json();
        isLoggedIn = data.is_admin;
        if (isLoggedIn) {
            showAdminPanel();
        } else {
            showLoginForm();
        }
    } catch (e) {
        showLoginForm();
    }
}

function showLoginForm() {
    document.body.innerHTML = `
    <div style="display:flex;align-items:center;justify-content:center;min-height:100vh;background:linear-gradient(135deg,#667eea,#764ba2);padding:20px">
        <div style="background:#fff;border-radius:20px;padding:40px;max-width:380px;width:100%;text-align:center;box-shadow:0 20px 60px rgba(0,0,0,0.2)">
            <div style="font-size:3rem;margin-bottom:12px">🔐</div>
            <h2 style="margin-bottom:8px;color:#2d3436">管理员登录</h2>
            <p style="color:#636e72;font-size:0.85rem;margin-bottom:24px">请输入管理员密码</p>
            <input type="password" id="loginPassword" placeholder="管理员密码"
                style="width:100%;padding:12px;border:1px solid #ddd;border-radius:10px;font-size:1rem;text-align:center;outline:none;margin-bottom:16px"
                onkeydown="if(event.key==='Enter')doLogin()">
            <button onclick="doLogin()" style="width:100%;padding:12px;background:linear-gradient(135deg,#667eea,#764ba2);color:#fff;border:none;border-radius:24px;font-size:1rem;font-weight:600;cursor:pointer">
                登录
            </button>
            <p id="loginError" style="color:#e74c3c;font-size:0.82rem;margin-top:12px;display:none">密码错误</p>
        </div>
    </div>`;
}

async function doLogin() {
    const pw = document.getElementById('loginPassword').value;
    try {
        const res = await fetch('/api/admin/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password: pw }),
        });
        const data = await res.json();
        if (data.success) {
            location.reload();
        } else {
            document.getElementById('loginError').style.display = 'block';
        }
    } catch (e) {
        document.getElementById('loginError').style.display = 'block';
    }
}

function showAdminPanel() {
    // 页面已由服务端渲染，直接加载数据
    loadAdminDishes();
    loadOrders();
    loadStats();
}

// ========== 数据加载 ==========

async function loadAdminDishes() {
    try {
        const res = await fetch('/api/dishes');
        adminDishes = await res.json();
        renderAdminDishes(adminDishes);
    } catch (e) {
        document.getElementById('adminDishList').innerHTML = '<div class="loading">请先登录</div>';
    }
}

async function loadOrders() {
    try {
        const res = await fetch('/api/orders');
        if (res.status === 401) {
            document.getElementById('orderList').innerHTML = '<div class="loading">请先登录查看</div>';
            return;
        }
        const orders = await res.json();
        renderOrders(orders);
    } catch (e) {
        document.getElementById('orderList').innerHTML = '<div class="loading">加载失败</div>';
    }
}

async function loadStats() {
    try {
        const [dishRes, orderRes] = await Promise.all([
            fetch('/api/dishes'),
            fetch('/api/orders'),
        ]);
        const dishes = await dishRes.json();
        document.getElementById('statDishCount').textContent = dishes.length;

        if (orderRes.status === 401) {
            document.getElementById('statOrderCount').textContent = '登录';
        } else {
            const orders = await orderRes.json();
            document.getElementById('statOrderCount').textContent = orders.length;
        }
    } catch (e) {
        document.getElementById('statDishCount').textContent = '-';
        document.getElementById('statOrderCount').textContent = '-';
    }
}

// ========== 菜品列表渲染 ==========

function renderAdminDishes(dishes) {
    const list = document.getElementById('adminDishList');
    if (!dishes.length) {
        list.innerHTML = '<div class="loading">暂无菜品</div>';
        return;
    }
    list.innerHTML = dishes.map(d => `
        <div class="admin-dish-item">
            <div class="admin-dish-emoji">${d.image_emoji}</div>
            <div class="admin-dish-info">
                <div class="dish-name">${d.name}</div>
                <span class="admin-dish-cat">${d.category} | ${d.price}元 | ${d.spice_level}辣 | ${d.calories}kcal</span>
            </div>
            <div class="admin-dish-actions">
                <button class="btn-sm" onclick="openEdit(${d.id})">编辑</button>
                <button class="btn-sm danger" onclick="removeDish(${d.id})">下架</button>
            </div>
        </div>
    `).join('');
}

function filterAdminDishes() {
    const q = document.getElementById('adminSearch').value.toLowerCase();
    const filtered = adminDishes.filter(d =>
        d.name.toLowerCase().includes(q) || d.category.toLowerCase().includes(q)
    );
    renderAdminDishes(filtered);
}

// ========== 添加菜品 ==========

async function addDish(e) {
    e.preventDefault();
    const name = document.getElementById('addName').value.trim();
    const category = document.getElementById('addCategory').value.trim() || '其他';
    const price = parseFloat(document.getElementById('addPrice').value) || 0;
    const emoji = document.getElementById('addEmoji').value || '🍽️';
    const desc = document.getElementById('addDesc').value.trim();
    const tags = document.getElementById('addTags').value.split(',').map(t => t.trim()).filter(Boolean);
    const spice = parseInt(document.getElementById('addSpice').value) || 0;
    const cal = parseInt(document.getElementById('addCal').value) || 0;

    if (!name) { alert('请输入菜品名称'); return; }

    try {
        const res = await fetch('/api/dishes', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, category, price, image_emoji: emoji, description: desc, tags, spice_level: spice, calories: cal }),
        });
        if (res.status === 401) { alert('请先登录'); location.reload(); return; }
        if (res.ok) {
            alert('添加成功！');
            document.getElementById('addDishForm').reset();
            loadAdminDishes();
            loadStats();
        } else {
            const err = await res.json();
            alert(err.error || '添加失败');
        }
    } catch (e) {
        alert('网络错误');
    }
}

// ========== 编辑菜品 ==========

function openEdit(id) {
    const dish = adminDishes.find(d => d.id === id);
    if (!dish) return;
    document.getElementById('editId').value = dish.id;
    document.getElementById('editName').value = dish.name;
    document.getElementById('editCategory').value = dish.category;
    document.getElementById('editPrice').value = dish.price;
    document.getElementById('editDesc').value = dish.description || '';
    document.getElementById('editTags').value = (dish.tags || []).join(', ');
    document.getElementById('editModal').classList.remove('hidden');
}

function closeEditModal() {
    document.getElementById('editModal').classList.add('hidden');
}

async function saveEditDish(e) {
    e.preventDefault();
    const id = document.getElementById('editId').value;
    const tags = document.getElementById('editTags').value.split(',').map(t => t.trim()).filter(Boolean);
    const data = {
        name: document.getElementById('editName').value.trim(),
        category: document.getElementById('editCategory').value.trim(),
        price: parseFloat(document.getElementById('editPrice').value) || 0,
        description: document.getElementById('editDesc').value.trim(),
        tags,
    };
    try {
        const res = await fetch(`/api/dishes/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        if (res.status === 401) { alert('请先登录'); location.reload(); return; }
        if (res.ok) {
            alert('修改成功！');
            closeEditModal();
            loadAdminDishes();
        } else {
            const err = await res.json();
            alert(err.error || '修改失败');
        }
    } catch (e) {
        alert('网络错误');
    }
}

// ========== 下架菜品 ==========

async function removeDish(id) {
    if (!confirm('确定下架？')) return;
    try {
        const res = await fetch(`/api/dishes/${id}`, { method: 'DELETE' });
        if (res.status === 401) { alert('请先登录'); location.reload(); return; }
        if (res.ok) {
            alert('已下架');
            loadAdminDishes();
            loadStats();
        }
    } catch (e) {
        alert('操作失败');
    }
}

// ========== 订单渲染 ==========

function renderOrders(orders) {
    const list = document.getElementById('orderList');
    if (!orders.length) {
        list.innerHTML = '<div class="loading">暂无订单</div>';
        return;
    }
    list.innerHTML = orders.map(o => `
        <div class="order-item">
            <div class="order-item-header">
                <span>订单 #${o.id}</span>
                <span>${o.created_at || ''}</span>
                ${o.mood ? `<span>${o.mood}</span>` : ''}
                ${o.fortune ? `<span>${o.fortune}</span>` : ''}
            </div>
            <div class="order-items">
                ${(o.items || []).map(i => `<span class="order-item-tag">${i.name} x${i.quantity}</span>`).join('')}
            </div>
            <div class="order-total">${o.total_price}元</div>
        </div>
    `).join('');
}
