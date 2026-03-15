{}
async function handleAuth(type) {
    const prefix = type === 'login' ? 'l' : 'r';
    const userVal = document.getElementById(prefix + '-user').value;
    const passVal = document.getElementById(prefix + '-password').value; // Проверь ID в HTML!
    const errorDiv = document.getElementById(prefix + '-error');

    // Очищаем прошлую ошибку
    errorDiv.innerText = "";

    try {
        const res = await fetch('/' + type, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                username: userVal, 
                password: passVal
            })
        });

        const data = await res.json();

        if (data.success) {
            if (type === 'register') {
                alert("Регистрация успешна!");
                switchView('view-login');
            } else {
                document.getElementById('p-username').innerText = data.username;
                document.getElementById('p-role').innerText = data.role;
                document.getElementById('p-date').innerText = data.reg_date;
                document.getElementById('user-initial').innerText = data.username[0].toUpperCase();
                switchView('view-profile');
            }
        } else {
            errorDiv.innerText = data.message;
        }
    } catch (e) {
        errorDiv.innerText = "Ошибка сервера. Проверьте терминал Python.";
    }
}
