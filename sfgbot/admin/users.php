<?php
global $pdo;

// Handle form submissions
if ($_SERVER['REQUEST_METHOD'] == 'POST') {
    if (isset($_POST['action'])) {
        if ($_POST['action'] == 'add') {
            $stmt = $pdo->prepare("INSERT INTO users (user_id, telegram_id, full_name, email, phone, delivery_address) VALUES (?, ?, ?, ?, ?, ?)");
            $stmt->execute([$_POST['user_id'], $_POST['telegram_id'], $_POST['full_name'], $_POST['email'], $_POST['phone'], $_POST['delivery_address']]);
        } elseif ($_POST['action'] == 'edit') {
            $stmt = $pdo->prepare("UPDATE users SET telegram_id = ?, full_name = ?, email = ?, phone = ?, delivery_address = ? WHERE user_id = ?");
            $stmt->execute([$_POST['telegram_id'], $_POST['full_name'], $_POST['email'], $_POST['phone'], $_POST['delivery_address'], $_POST['user_id']]);
        } elseif ($_POST['action'] == 'delete') {
            $stmt = $pdo->prepare("DELETE FROM users WHERE user_id = ?");
            $stmt->execute([$_POST['user_id']]);
        }
    }
}

$users = $pdo->query("SELECT * FROM users")->fetchAll(PDO::FETCH_ASSOC);
?>

<h2>Пользователи</h2>

<!-- Add User Form -->
<div>
    <h3>Добавить пользователя</h3>
    <form method="POST" action="index.php?page=users">
        <input type="hidden" name="action" value="add">
        <div class="grid grid-cols-1 md:grid-cols-2">
            <input type="number" name="user_id" placeholder="ID пользователя" required>
            <input type="number" name="telegram_id" placeholder="Telegram ID" required>
            <input type="text" name="full_name" placeholder="Полное имя">
            <input type="email" name="email" placeholder="Email">
            <input type="text" name="phone" placeholder="Телефон">
            <input type="text" name="delivery_address" placeholder="Адрес доставки">
        </div>
        <button type="submit">Добавить</button>
    </form>
</div>

<!-- Users Table -->
<table>
    <thead>
        <tr>
            <th>ID пользователя</th>
            <th>Telegram ID</th>
            <th>Полное имя</th>
            <th>Email</th>
            <th>Телефон</th>
            <th>Адрес доставки</th>
            <th>Дата создания</th>
            <th>Действия</th>
        </tr>
    </thead>
    <tbody>
        <?php foreach ($users as $user): ?>
            <tr>
                <td><?php echo htmlspecialchars($user['user_id']); ?></td>
                <td><?php echo htmlspecialchars($user['telegram_id']); ?></td>
                <td><?php echo htmlspecialchars($user['full_name'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($user['email'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($user['phone'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($user['delivery_address'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($user['created_at']); ?></td>
                <td>
                    <button class="edit" onclick="editUser(<?php echo htmlspecialchars(json_encode($user)); ?>)">Редактировать</button>
                    <form method="POST" action="index.php?page=users" class="inline">
                        <input type="hidden" name="action" value="delete">
                        <input type="hidden" name="user_id" value="<?php echo htmlspecialchars($user['user_id']); ?>">
                        <button type="submit" class="delete" onclick="return confirm('Вы уверены?')">Удалить</button>
                    </form>
                </td>
            </tr>
        <?php endforeach; ?>
    </tbody>
</table>

<script>
function editUser(user) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = 'index.php?page=users';
    form.className = 'modal';
    form.innerHTML = `
        <div class="modal-content">
            <h3>Редактировать пользователя</h3>
            <input type="hidden" name="action" value="edit">
            <input type="hidden" name="user_id" value="${user.user_id}">
            <div class="grid grid-cols-1 md:grid-cols-2">
                <input type="number" name="telegram_id" value="${user.telegram_id}" placeholder="Telegram ID" required>
                <input type="text" name="full_name" value="${user.full_name || ''}" placeholder="Полное имя">
                <input type="email" name="email" value="${user.email || ''}" placeholder="Email">
                <input type="text" name="phone" value="${user.phone || ''}" placeholder="Телефон">
                <input type="text" name="delivery_address" value="${user.delivery_address || ''}" placeholder="Адрес доставки">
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