# Task Manager 📝

React assignment: manage an array in state by adding tasks and toggling their completion status immutably.

## 🚀 Getting Started

Open the folder in Visual Studio Code and run:

```bash
npm install
npm run dev
```

Then open `http://localhost:5173` in your browser.

## 📂 Project Structure

```
task-manager-app/
├── index.html
├── package.json
├── vite.config.js
├── .gitignore
└── src/
    ├── main.jsx            # React entry point
    ├── App.jsx             # Root component
    ├── App.css
    ├── index.css           # Global styles
    ├── TaskManager.jsx     # ⭐ Main assignment component
    └── TaskManager.css     # Component styles
```

## ✅ Requirements Met

- **`tasks` state** initialized as an empty array `[]`
- Each task has `id` (`Date.now()`), `title`, and `completed` properties
- **`addTask(title)`** adds a new task immutably using the spread operator `[...prevTasks, newTask]`
- **`toggleTaskCompletion(id)`** flips `completed` immutably using `.map()` and spread `{ ...task, completed: !task.completed }`
- **Input field** for user-provided task titles (supports Enter key)
- **Toggle button** next to each task calls `toggleTaskCompletion` with the task's id
- **Completion status** displayed for each task in real time

## 🎓 React Concepts Demonstrated

- `useState` with an array
- Immutable array updates with spread operator
- Immutable object updates inside `.map()`
- Controlled input with `onChange`
- Event-driven state updates
