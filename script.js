import { initializeApp } from 'https://www.gstatic.com/firebasejs/10.7.1/firebase-app.js';
import { getAuth, createUserWithEmailAndPassword, signInWithEmailAndPassword, signOut, onAuthStateChanged } from 'https://www.gstatic.com/firebasejs/10.7.1/firebase-auth.js';
import { getStorage, ref, uploadBytes, getDownloadURL } from 'https://www.gstatic.com/firebasejs/10.7.1/firebase-storage.js';
import { firebaseConfig } from './firebase-config.js';

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const storage = getStorage(app);

// Check if user is logged in (redirect to dashboard if yes)
onAuthStateChanged(auth, (user) => {
    if (user && window.location.pathname.includes('login.html')) window.location.href = 'dashboard.html';
    if (user && window.location.pathname.includes('register.html')) window.location.href = 'dashboard.html';
    if (!user && window.location.pathname.includes('dashboard.html')) window.location.href = 'login.html';
});

// Register Form
const registerForm = document.getElementById('registerForm');
if (registerForm) {
    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const firstName = document.getElementById('firstName').value;
        const lastName = document.getElementById('lastName').value;
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const phone = document.getElementById('phone').value;
        const gender = document.querySelector('input[name="gender"]:checked').value;

        try {
            // Create user in Firebase Auth
            const userCredential = await createUserWithEmailAndPassword(auth, email, password);
            // Optional: Save extra user data to Firestore (firstName, etc.)
            console.log('User registered:', userCredential.user);
            alert('Registration successful!');
            window.location.href = 'dashboard.html';
        } catch (error) {
            alert('Error: ' + error.message);
        }
    });
}

// Login Form
const loginForm = document.getElementById('loginForm');
if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;

        try {
            await signInWithEmailAndPassword(auth, email, password);
            alert('Login successful!');
            window.location.href = 'dashboard.html';
        } catch (error) {
            alert('Error: ' + error.message);
        }
    });
}

// Dashboard: File Upload
const uploadForm = document.getElementById('uploadForm');
if (uploadForm) {
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const file = document.getElementById('fileInput').files[0];
        if (!file) return alert('Select a file!');

        const storageRef = ref(storage, `papers/${file.name}`);
        try {
            // Upload file
            await uploadBytes(storageRef, file);
            const url = await getDownloadURL(storageRef);
            console.log('File uploaded:', url);

            // Placeholder for AI Summarization
            // TODO: Integrate OpenAI API here. Example: Send file content to OpenAI for summary.
            // Use fetch to call OpenAI: https://platform.openai.com/docs/api-reference
            document.getElementById('summary').style.display = 'block';
            document.getElementById('summaryText').textContent = 'File uploaded! Real summary: Integrate OpenAI GPT to extract text from PDF and summarize.';

        } catch (error) {
            alert('Upload error: ' + error.message);
        }
    });

    // Logout
    document.getElementById('logout').addEventListener('click', async () => {
        await signOut(auth);
        window.location.href = 'index.html';
    });
}