<?php
global $pdo;
$stats = [
    'users' => $pdo->query("SELECT COUNT(*) FROM users")->fetchColumn(),
    'products' => $pdo->query("SELECT COUNT(*) FROM products")->fetchColumn(),
    'categories' => $pdo->query("SELECT COUNT(*) FROM categories")->fetchColumn(),
    'orders' => $pdo->query("SELECT COUNT(*) FROM orders")->fetchColumn(),
    'order_items' => $pdo->query("SELECT COUNT(*) FROM order_items")->fetchColumn(),
    'cart_items' => $pdo->query("SELECT COUNT(*) FROM cart_items")->fetchColumn(),
];
$labels = [
    'users' => 'Пользователи',
    'products' => 'Товары',
    'categories' => 'Категории',
    'orders' => 'Заказы',
    'order_items' => 'Элементы заказа',
    'cart_items' => 'Корзина'
];
?>

<h2>Главная</h2>
<div class="dashboard-grid">
    <?php foreach ($stats as $key => $value): ?>
        <div class="card">
            <h3><?php echo htmlspecialchars($labels[$key]); ?></h3>
            <p><?php echo htmlspecialchars($value); ?></p>
        </div>
    <?php endforeach; ?>
</div>