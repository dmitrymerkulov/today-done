<?php
global $pdo;

// Handle form submissions
if ($_SERVER['REQUEST_METHOD'] == 'POST') {
    if (isset($_POST['action'])) {
        if ($_POST['action'] == 'add') {
            $stmt = $pdo->prepare("INSERT INTO orders (user_id, status, delivery_method, delivery_address, delivery_date) VALUES (?, ?, ?, ?, ?)");
            $stmt->execute([$_POST['user_id'], $_POST['status'], $_POST['delivery_method'], $_POST['delivery_address'], $_POST['delivery_date']]);
        } elseif ($_POST['action'] == 'edit') {
            $stmt = $pdo->prepare("UPDATE orders SET user_id = ?, status = ?, delivery_method = ?, delivery_address = ?, delivery_date = ? WHERE id = ?");
            $stmt->execute([$_POST['user_id'], $_POST['status'], $_POST['delivery_method'], $_POST['delivery_address'], $_POST['delivery_date'], $_POST['id']]);
        } elseif ($_POST['action'] == 'delete') {
            $stmt = $pdo->prepare("DELETE FROM orders WHERE id = ?");
            $stmt->execute([$_POST['id']]);
        }
    }
}

$orders = $pdo->query("SELECT o.*, u.full_name FROM orders o LEFT JOIN users u ON o.user_id = u.user_id")->fetchAll(PDO::FETCH_ASSOC);
$users = $pdo->query("SELECT user_id, full_name FROM users")->fetchAll(PDO::FETCH_ASSOC);
?>

<h2>Заказы</h2>

<!-- Add Order Form -->
<div>
    <h3>Добавить заказ</h3>
    <form method="POST" action="index.php?page=orders">
        <input type="hidden" name="action" value="add">
        <div class="grid grid-cols-1 md:grid-cols-2">
            <select name="user_id" required>
                <option value="">Выберите пользователя</option>
                <?php foreach ($users as $user): ?>
                    <option value="<?php echo htmlspecialchars($user['user_id']); ?>"><?php echo htmlspecialchars($user['full_name']); ?></option>
                <?php endforeach; ?>
            </select>
            <select name="status" required>
                <option value="new">Новый</option>
                <option value="processing">В обработке</option>
                <option value="shipped">Отправлен</option>
                <option value="completed">Завершён</option>
                <option value="cancelled">Отменён</option>
            </select>
            <select name="delivery_method">
                <option value="">Выберите способ доставки</option>
                <option value="pickup">Самовывоз</option>
                <option value="delivery">Доставка</option>
            </select>
            <input type="text" name="delivery_address" placeholder="Адрес доставки">
            <input type="datetime-local" name="delivery_date" placeholder="Дата доставки">
        </div>
        <button type="submit">Добавить</button>
    </form>
</div>

<!-- Orders Table -->
<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Пользователь</th>
            <th>Статус</th>
            <th>Способ доставки</th>
            <th>Адрес доставки</th>
            <th>Дата доставки</th>
            <th>Дата создания</th>
            <th>Действия</th>
        </tr>
    </thead>
    <tbody>
        <?php foreach ($orders as $order): ?>
            <tr>
                <td><?php echo htmlspecialchars($order['id']); ?></td>
                <td><?php echo htmlspecialchars($order['full_name'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($order['status']); ?></td>
                <td><?php echo htmlspecialchars($order['delivery_method'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($order['delivery_address'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($order['delivery_date'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($order['created_at']); ?></td>
                <td>
                    <button class="edit" onclick="editOrder(<?php echo htmlspecialchars(json_encode($order)); ?>)">Редактировать</button>
                    <form method="POST" action="index.php?page=orders" class="inline">
                        <input type="hidden" name="action" value="delete">
                        <input type="hidden" name="id" value="<?php echo htmlspecialchars($order['id']); ?>">
                        <button type="submit" class="delete" onclick="return confirm('Вы уверены?')">Удалить</button>
                    </form>
                </td>
            </tr>
        <?php endforeach; ?>
    </tbody>
</table>

<script>
function editOrder(order) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = 'index.php?page=orders';
    form.className = 'modal';
    form.innerHTML = `
        <div class="modal-content">
            <h3>Редактировать заказ</h3>
            <input type="hidden" name="action" value="edit">
            <input type="hidden" name="id" value="${order.id}">
            <div class="grid grid-cols-1 md:grid-cols-2">
                <select name="user_id" required>
                    <option value="">Выберите пользователя</option>
                    <?php foreach ($users as $user): ?>
                        <option value="<?php echo htmlspecialchars($user['user_id']); ?>" ${order.user_id == <?php echo $user['user_id']; ?> ? 'selected' : ''}>
                            <?php echo htmlspecialchars($user['full_name']); ?>
                        </option>
                    <?php endforeach; ?>
                </select>
                <select name="status" required>
                    <option value="new" ${order.status == 'new' ? 'selected' : ''}>Новый</option>
                    <option value="processing" ${order.status == 'processing' ? 'selected' : ''}>В обработке</option>
                    <option value="shipped" ${order.status == 'shipped' ? 'selected' : ''}>Отправлен</option>
                    <option value="completed" ${order.status == 'completed' ? 'selected' : ''}>Завершён</option>
                    <option value="cancelled" ${order.status == 'cancelled' ? 'selected' : ''}>Отменён</option>
                </select>
                <select name="delivery_method">
                    <option value="">Выберите способ доставки</option>
                    <option value="pickup" ${order.delivery_method == 'pickup' ? 'selected' : ''}>Самовывоз</option>
                    <option value="delivery" ${order.delivery_method == 'delivery' ? 'selected' : ''}>Доставка</option>
                </select>
                <input type="text" name="delivery_address" value="${order.delivery_address || ''}" placeholder="Адрес доставки">
                <input type="datetime-local" name="delivery_date" value="${order.delivery_date ? order.delivery_date.replace(' ', 'T') : ''}" placeholder="Дата доставки">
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