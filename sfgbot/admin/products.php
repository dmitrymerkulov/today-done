<?php
global $pdo;

// Handle form submissions
if ($_SERVER['REQUEST_METHOD'] == 'POST') {
    if (isset($_POST['action'])) {
        if ($_POST['action'] == 'add') {
            $stmt = $pdo->prepare("INSERT INTO products (category_id, name, description, price, stock_quantity, photo_url) VALUES (?, ?, ?, ?, ?, ?)");
            $stmt->execute([$_POST['category_id'], $_POST['name'], $_POST['description'], $_POST['price'], $_POST['stock_quantity'], $_POST['photo_url']]);
        } elseif ($_POST['action'] == 'edit') {
            $stmt = $pdo->prepare("UPDATE products SET category_id = ?, name = ?, description = ?, price = ?, stock_quantity = ?, photo_url = ? WHERE id = ?");
            $stmt->execute([$_POST['category_id'], $_POST['name'], $_POST['description'], $_POST['price'], $_POST['stock_quantity'], $_POST['photo_url'], $_POST['id']]);
        } elseif ($_POST['action'] == 'delete') {
            $stmt = $pdo->prepare("DELETE FROM products WHERE id = ?");
            $stmt->execute([$_POST['id']]);
        }
    }
}

$products = $pdo->query("SELECT p.*, c.name as category_name FROM products p LEFT JOIN categories c ON p.category_id = c.id")->fetchAll(PDO::FETCH_ASSOC);
$categories = $pdo->query("SELECT * FROM categories")->fetchAll(PDO::FETCH_ASSOC);
?>

<h2>Товары</h2>

<!-- Add Product Form -->
<div>
    <h3>Добавить товар</h3>
    <form method="POST" action="index.php?page=products">
        <input type="hidden" name="action" value="add">
        <div class="grid grid-cols-1 md:grid-cols-2">
            <select name="category_id" required>
                <option value="">Выберите категорию</option>
                <?php foreach ($categories as $category): ?>
                    <option value="<?php echo htmlspecialchars($category['id']); ?>"><?php echo htmlspecialchars($category['name']); ?></option>
                <?php endforeach; ?>
            </select>
            <input type="text" name="name" placeholder="Название" required>
            <input type="text" name="description" placeholder="Описание">
            <input type="number" name="price" placeholder="Цена" step="0.01" required>
            <input type="number" name="stock_quantity" placeholder="Количество на складе" required>
            <input type="text" name="photo_url" placeholder="URL фото">
        </div>
        <button type="submit">Добавить</button>
    </form>
</div>

<!-- Products Table -->
<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Категория</th>
            <th>Название</th>
            <th>Описание</th>
            <th>Цена</th>
            <th>Количество на складе</th>
            <th>URL фото</th>
            <th>Действия</th>
        </tr>
    </thead>
    <tbody>
        <?php foreach ($products as $product): ?>
            <tr>
                <td><?php echo htmlspecialchars($product['id']); ?></td>
                <td><?php echo htmlspecialchars($product['category_name'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($product['name']); ?></td>
                <td><?php echo htmlspecialchars($product['description'] ?? ''); ?></td>
                <td><?php echo htmlspecialchars($product['price']); ?></td>
                <td><?php echo htmlspecialchars($product['stock_quantity']); ?></td>
                <td><?php echo htmlspecialchars($product['photo_url'] ?? ''); ?></td>
                <td>
                    <button class="edit" onclick="editProduct(<?php echo htmlspecialchars(json_encode($product)); ?>)">Редактировать</button>
                    <form method="POST" action="index.php?page=products" class="inline">
                        <input type="hidden" name="action" value="delete">
                        <input type="hidden" name="id" value="<?php echo htmlspecialchars($product['id']); ?>">
                        <button type="submit" class="delete" onclick="return confirm('Вы уверены?')">Удалить</button>
                    </form>
                </td>
            </tr>
        <?php endforeach; ?>
    </tbody>
</table>

<script>
function editProduct(product) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = 'index.php?page=products';
    form.className = 'modal';
    form.innerHTML = `
        <div class="modal-content">
            <h3>Редактировать товар</h3>
            <input type="hidden" name="action" value="edit">
            <input type="hidden" name="id" value="${product.id}">
            <div class="grid grid-cols-1 md:grid-cols-2">
                <select name="category_id" required>
                    <option value="">Выберите категорию</option>
                    <?php foreach ($categories as $category): ?>
                        <option value="<?php echo htmlspecialchars($category['id']); ?>" ${product.category_id == <?php echo $category['id']; ?> ? 'selected' : ''}>
                            <?php echo htmlspecialchars($category['name']); ?>
                        </option>
                    <?php endforeach; ?>
                </select>
                <input type="text" name="name" value="${product.name}" placeholder="Название" required>
                <input type="text" name="description" value="${product.description || ''}" placeholder="Описание">
                <input type="number" name="price" value="${product.price}" step="0.01" placeholder="Цена" required>
                <input type="number" name="stock_quantity" value="${product.stock_quantity}" placeholder="Количество на складе" required>
                <input type="text" name="photo_url" value="${product.photo_url || ''}" placeholder="URL фото">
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