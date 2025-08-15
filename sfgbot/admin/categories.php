<?php
global $pdo;

// Handle form submissions
if ($_SERVER['REQUEST_METHOD'] == 'POST') {
    if (isset($_POST['action'])) {
        if ($_POST['action'] == 'add') {
            $stmt = $pdo->prepare("INSERT INTO categories (name) VALUES (?)");
            $stmt->execute([$_POST['name']]);
        } elseif ($_POST['action'] == 'edit') {
            $stmt = $pdo->prepare("UPDATE categories SET name = ? WHERE id = ?");
            $stmt->execute([$_POST['name'], $_POST['id']]);
        } elseif ($_POST['action'] == 'delete') {
            $stmt = $pdo->prepare("DELETE FROM categories WHERE id = ?");
            $stmt->execute([$_POST['id']]);
        }
    }
}

$categories = $pdo->query("SELECT * FROM categories")->fetchAll(PDO::FETCH_ASSOC);
?>

<h2>Категории</h2>

<!-- Add Category Form -->
<div>
    <h3>Добавить категорию</h3>
    <form method="POST" action="index.php?page=categories">
        <input type="hidden" name="action" value="add">
        <div class="grid grid-cols-1">
            <input type="text" name="name" placeholder="Название категории" required>
        </div>
        <button type="submit">Добавить</button>
    </form>
</div>

<!-- Categories Table -->
<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Название</th>
            <th>Действия</th>
        </tr>
    </thead>
    <tbody>
        <?php foreach ($categories as $category): ?>
            <tr>
                <td><?php echo htmlspecialchars($category['id']); ?></td>
                <td><?php echo htmlspecialchars($category['name']); ?></td>
                <td>
                    <button class="edit" onclick="editCategory(<?php echo htmlspecialchars(json_encode($category)); ?>)">Редактировать</button>
                    <form method="POST" action="index.php?page=categories" class="inline">
                        <input type="hidden" name="action" value="delete">
                        <input type="hidden" name="id" value="<?php echo htmlspecialchars($category['id']); ?>">
                        <button type="submit" class="delete" onclick="return confirm('Вы уверены?')">Удалить</button>
                    </form>
                </td>
            </tr>
        <?php endforeach; ?>
    </tbody>
</table>

<script>
function editCategory(category) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = 'index.php?page=categories';
    form.className = 'modal';
    form.innerHTML = `
        <div class="modal-content">
            <h3>Редактировать категорию</h3>
            <input type="hidden" name="action" value="edit">
            <input type="hidden" name="id" value="${category.id}">
            <div class="grid grid-cols-1">
                <input type="text" name="name" value="${category.name}" placeholder="Название категории" required>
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