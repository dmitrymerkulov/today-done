<?php
global $pdo;

// Handle form submissions
if ($_SERVER['REQUEST_METHOD'] == 'POST') {
    if (isset($_POST['action'])) {
        if ($_POST['action'] == 'add') {
            $stmt = $pdo->prepare("INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?)");
            $stmt->execute([$_POST['user_id'], $_POST['product_id'], $_POST['quantity']]);
        } elseif ($_POST['action'] == 'edit') {
            $stmt = $pdo->prepare("UPDATE cart_items SET user_id = ?, product_id = ?, quantity = ? WHERE id = ?");
            $stmt->execute([$_POST['user_id'], $_POST['product_id'], $_POST['quantity'], $_POST['id']]);
        } elseif ($_POST['action'] == 'delete') {
            $stmt = $pdo->prepare("DELETE FROM cart_items WHERE id = ?");
            $stmt->execute([$_POST['id']]);
        }
    }
}

$cart_items = $pdo->query("SELECT ci.*, u.full_name, p.name as product_name FROM cart_items ci LEFT JOIN users u ON ci.user_id = u.user_id LEFT JOIN products p ON ci.product_id = p.id")->fetchAll(PDO::FETCH_ASSOC);
$users = $pdo->query("SELECT user_id, full_name FROM users")->fetchAll(PDO::FETCH_ASSOC);
$products = $pdo->query("SELECT id, name FROM products")->fetchAll(PDO::FETCH_ASSOC);
?>

<h2>Корзина</h2>

<!-- Add Cart Item Form -->
<div>
    <h3>Добавить элемент корзины</h3>
    <form method="POST" action="index.php?page=cart_items">
        <input type="hidden" name="action" value="add">
        <div class="grid grid-cols-1 md:grid-cols-2">
            <select name="user_id" required>
                <option value="">Выберите пользователя</option>
                <?php foreach ($users as $user): ?>
                    <option value="<?php echo htmlspecialchars($user['user_id']); ?>"><?php echo htmlspecialchars($user['full_name']); ?></option>
                <?php endforeach; ?>
            </select>
            <select name="product_id" required>
                <option value="">Выберите товар</option>
                <?php foreach ($products as $product): ?>
                    <option value="<?php echo htmlspecialchars($product['id']); ?>"><?php echo htmlspecialchars($product['name']); ?></option>
                <?php endforeach; ?>
            </select>
            <input type="number" name="quantity" placeholder="Количество" required>
        </div>
        <button type="submit">Добавить</button>
    </form>
</div>

<!-- Cart Items Table -->
<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Пользователь</th>
            <th>Товар</th>
            <th>Количество</th>
            <th>Действия</th>
        </tr>
    </thead>
    <tbody>
        <?php foreach ($cart_items as $item): ?>
            <tr>
                <td><?php echo htmlspecialchars($item['id']); ?></td>
                <td><?php echo htmlspecialchars($item['full_name'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($item['product_name'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($item['quantity']); ?></td>
                <td>
                    <button class="edit" onclick="editCartItem(<?php echo htmlspecialchars(json_encode($item)); ?>)">Редактировать</button>
                    <form method="POST" action="index.php?page=cart_items" class="inline">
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
function editCartItem(item) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = 'index.php?page=cart_items';
    form.className = 'modal';
    form.innerHTML = `
        <div class="modal-content">
            <h3>Редактировать элемент корзины</h3>
            <input type="hidden" name="action" value="edit">
            <input type="hidden" name="id" value="${item.id}">
            <div class="grid grid-cols-1 md:grid-cols-2">
                <select name="user_id" required>
                    <option value="">Выберите пользователя</option>
                    <?php foreach ($users as $user): ?>
                        <option value="<?php echo htmlspecialchars($user['user_id']); ?>" ${item.user_id == <?php echo $user['user_id']; ?> ? 'selected' : ''}>
                            <?php echo htmlspecialchars($user['full_name']); ?>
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