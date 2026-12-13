import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";

const firebaseConfig = {
  apiKey: "AIzaSyA52B6o8FMGdW74AxmpYl8vZd6hL-4XR3s",
  authDomain: "anisense-83110.firebaseapp.com",
  projectId: "anisense-83110",
  storageBucket: "anisense-83110.firebasestorage.app",
  messagingSenderId: "875793315791",
  appId: "1:875793315791:web:bf6e6962fcefec9c9f04ba",
  measurementId: "G-EYECNNJ8GZ",
};

const app = initializeApp(firebaseConfig);

export const auth = getAuth(app);
