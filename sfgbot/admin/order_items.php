<?php
global $pdo;

// Handle form submissions
if ($_SERVER['REQUEST_METHOD'] == 'POST') {
    if (isset($_POST['action'])) {
        if ($_POST['action'] == 'add') {
            $stmt = $pdo->prepare("INSERT INTO order_items (order_id, product_id, quantity, price_at_time) VALUES (?, ?, ?, ?)");
            $stmt->execute([$_POST['order_id'], $_POST['product_id'], $_POST['quantity'], $_POST['price_at_time']]);
        } elseif ($_POST['action'] == 'edit') {
            $stmt = $pdo->prepare("UPDATE order_items SET order_id = ?, product_id = ?, quantity = ?, price_at_time = ? WHERE id = ?");
            $stmt->execute([$_POST['order_id'], $_POST['product_id'], $_POST['quantity'], $_POST['price_at_time'], $_POST['id']]);
        } elseif ($_POST['action'] == 'delete') {
            $stmt = $pdo->prepare("DELETE FROM order_items WHERE id = ?");
            $stmt->execute([$_POST['id']]);
        }
    }
}

$order_items = $pdo->query("SELECT oi.*, o.id as order_id, p.name as product_name FROM order_items oi LEFT JOIN orders o ON oi.order_id = o.id LEFT JOIN products p ON oi.product_id = p.id

")->fetchAll(PDO::FETCH_ASSOC);
$orders = $pdo->query("SELECT id FROM orders")->fetchAll(PDO::FETCH_ASSOC);
$products = $pdo->query("SELECT id, name FROM products")->fetchAll(PDO::FETCH_ASSOC);
?>

<h2>Элементы заказа</h2>

<!-- Add Order Item Form -->
<div>
    <h3>Добавить элемент заказа</h3>
    <form method="POST" action="index.php?page=order_items">
        <input type="hidden" name="action" value="add">
        <div class="grid grid-cols-1 md:grid-cols-2">
            <select name="order_id" required>
                <option value="">Выберите заказ</option>
                <?php foreach ($orders as $order): ?>
                    <option value="<?php echo htmlspecialchars($order['id']); ?>">Заказ #<?php echo htmlspecialchars($order['id']); ?></option>
                <?php endforeach; ?>
            </select>
            <select name="product_id" required>
                <option value="">Выберите товар</option>
                <?php foreach ($products as $product): ?>
                    <option value="<?php echo htmlspecialchars($product['id']); ?>"><?php echo htmlspecialchars($product['name']); ?></option>
                <?php endforeach; ?>
            </select>
            <input type="number" name="quantity" placeholder="Количество" required>
            <input type="number" name="price_at_time" placeholder="Цена на момент заказа" step="0.01" required>
        </div>
        <button type="submit">Добавить</button>
    </form>
</div>

<!-- Order Items Table -->
<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>ID заказа</th>
            <th>Товар</th>
            <th>Количество</th>
            <th>Цена на момент заказа</th>
            <th>Действия</th>
        </tr>
    </thead>
    <tbody>
        <?php foreach ($order_items as $item): ?>
            <tr>
                <td><?php echo htmlspecialchars($item['id']); ?></td>
                <td><?php echo htmlspecialchars($item['order_id']); ?></td>
                <td><?php echo htmlspecialchars($item['product_name'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($item['quantity']); ?></td>
                <td><?php echo htmlspecialchars($item['price_at_time']); ?></td>
                <td>
                    <button class="edit" onclick="editOrderItem(<?php echo htmlspecialchars(json_encode($item)); ?>)">Редактировать</button>
                    <form method="POST" action="index.php?page=order_items" class="inline">
                        <input type="hidden" name="action" value="delete">
                        <input type="hidden" name="id" value="<?php echo htmlspecialchars($item['id']); ?>">
                        <button type="submit" class="delete" onclick="return confirm('Вы уверены?')">Удалить</button>
                    </form>
                </td>
            </tr>
        <?php endforeach; ?>
    </tbody>
</table>

<script>
function editOrderItem(item) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = 'index.php?page=order_items';
    form.className = 'modal';
    form.innerHTML = `
        <div class="modal-content">
            <h3>Редактировать элемент заказа</h3>
            <input type="hidden" name="action" value="edit">
            <input type="hidden" name="id" value="${item.id}">
            <div class="grid grid-cols-1 md:grid-cols-2">
                <select name="order_id" required>
                    <option value="">Выберите заказ</option>
                    <?php foreach ($orders as $order): ?>
                        <option value="<?php echo htmlspecialchars($order['id']); ?>" ${item.order_id == <?php echo $order['id']; ?> ? 'selected' : ''}>
                            Заказ #<?php echo htmlspecialchars($order['id']); ?>
                        </option>
                    <?php endforeach; ?>
                </select>
                <select name="product_id" required>
                    <option value="">Выберите товар</option>
                    <?php foreach ($products as $product): ?>
                        <option value="<?php echo htmlspecialchars($product['id']); ?>" ${item.product_id == <?php echo $product['id']; ?> ? 'selected' : ''}>
                            <?php echo htmlspecialchars($product['name']); ?>
                        </option>
                    <?php endforeach; ?>
                </select>
                <input type="number" name="quantity" value="${item.quantity}" placeholder="Количество" required>
                <input type="number" name="price_at_time" value="${item.price_at_time}" step="0.01" placeholder="Цена на момент заказа" required>
            </div>
            <div class="mt-4 flex justify-end">
                <button type="submit">Сохранить</button>
                <button type="button" class="cancel" onclick="this.closest('form').remove()">Отмена</button>
            </div>
        </div>
    `;
    document.body.appendChild(form);
}
</script>