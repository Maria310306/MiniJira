
# main.py
import streamlit as st
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import heapq
from datetime import datetime, date
import pandas as pd
import io
import csv
from collections import deque, defaultdict
import time
import hashlib

import base64

def add_bg(image_file):
    with open(image_file, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()
    
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
add_bg("grey.png")   # or .jpg


col_logo, col_title = st.columns([1,4])
with col_logo:
    st.image("Logo2.png", width=200)
with col_title:
    st.markdown("<h1 style='margin-top: 18px;'>MiniJira</h1>", unsafe_allow_html=True)

# ------------------------------
# Messaging Backend (integrated from friend's file, simplified)
# ------------------------------

class Message:
    def __init__(self, sender_id: str, receiver_id: str, content: str, timestamp: datetime = None):
        self.sender_id = sender_id
        self.receiver_id = receiver_id
        self.content = content
        self.timestamp = timestamp or datetime.now()
        self.message_id = self._generate_message_id()
    def _generate_message_id(self) -> str:
        hash_input = f"{self.sender_id}{self.receiver_id}{self.timestamp}{self.content}"
        return hashlib.md5(hash_input.encode()).hexdigest()[:12]
    def to_dict(self):
        return {
            "message_id": self.message_id,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "content": self.content,
            "timestamp": self.timestamp
        }

class User:
    def __init__(self, user_id: str, username: str, password: str, email: str, avatar: str = "👤", role: str = "Developer"):
        self.user_id = user_id
        self.username = username
        self.password_hash = self._hash_password(password)
        self.email = email
        self.avatar = avatar
        self.role = role
        self.created_at = datetime.now()
        self.last_seen = datetime.now()
        self.connections = set()
    def _hash_password(self, password: str) -> str:
        return hashlib.md5(password.encode()).hexdigest()
    def verify_password(self, password: str) -> bool:
        return self._hash_password(password) == self.password_hash
    def add_connection(self, user_id: str):
        self.connections.add(user_id)
    def to_dict(self):
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "avatar": self.avatar,
            "role": self.role,
            "created_at": self.created_at,
            "last_seen": self.last_seen
        }

class MessagingBackend:
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.username_index: Dict[str, str] = {}
        self.conversations: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.connection_graph: Dict[str, set] = defaultdict(set)
        self._initialize_demo_data()
    def _generate_user_id(self, username: str) -> str:
        timestamp = str(datetime.now().timestamp())
        return hashlib.md5(f"{username}{timestamp}".encode()).hexdigest()[:10]
    def _get_conversation_key(self, user1_id: str, user2_id: str) -> str:
        return f"{min(user1_id, user2_id)}_{max(user1_id, user2_id)}"
    def create_user(self, username: str, password: str, email: str, avatar: str = "👤", role: str = "Developer") -> Optional[User]:
        time.sleep(0.02)
        if username in self.username_index:
            return None
        user_id = self._generate_user_id(username)
        user = User(user_id, username, password, email, avatar, role)
        self.users[user_id] = user
        self.username_index[username] = user_id
        return user
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        time.sleep(0.02)
        user_id = self.username_index.get(username)
        if not user_id:
            return None
        user = self.users.get(user_id)
        if user and user.verify_password(password):
            user.last_seen = datetime.now()
            return user
        return None
    def send_message(self, sender_id: str, receiver_id: str, content: str) -> Optional[Message]:
        time.sleep(0.01)
        if sender_id not in self.users or receiver_id not in self.users:
            return None
        message = Message(sender_id, receiver_id, content)
        conv_key = self._get_conversation_key(sender_id, receiver_id)
        self.conversations[conv_key].append(message)
        return message
    def get_messages(self, user1_id: str, user2_id: str, limit: int = 100) -> List[Message]:
        time.sleep(0.005)
        conv_key = self._get_conversation_key(user1_id, user2_id)
        messages = list(self.conversations[conv_key])
        messages_sorted = sorted(messages, key=lambda m: m.timestamp)
        return messages_sorted[-limit:]
    def get_all_users(self, exclude_user_id: Optional[str] = None) -> List[User]:
        users = list(self.users.values())
        if exclude_user_id:
            users = [u for u in users if u.user_id != exclude_user_id]
        return users
    def _initialize_demo_data(self):
        demo = [
            ("alice", "alice123", "alice@example.com", "👩", "Client"),
            ("bob", "bob456", "bob@example.com", "👨", "Developer"),
            ("charlie", "charlie789", "charlie@example.com", "🧑", "Developer"),
            ("diana", "diana321", "diana@example.com", "👩‍💼", "Admin")
        ]
        for u, p, e, a, r in demo:
            self.create_user(u, p, e, a, r)
        # sample messages
        u1 = self.username_index.get("alice")
        u2 = self.username_index.get("bob")
        if u1 and u2:
            self.send_message(u1, u2, "Hello Bob, looking forward to the project updates.")
            self.send_message(u2, u1, "Hi Alice! Will update you soon.")

# ------------------------------
# Project management DSA and structures
# ------------------------------

class NodeSimple:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedListSimple:
    def __init__(self):
        self.head = None
    def add(self, data):
        new_node = NodeSimple(data)
        if not self.head:
            self.head = new_node
            return
        cur = self.head
        while cur.next:
            cur = cur.next
        cur.next = new_node
    def get_all(self):
        items = []
        cur = self.head
        while cur:
            items.append(cur.data)
            cur = cur.next
        return items

@dataclass
class TaskItem:
    name: str
    assigned_to: Optional[str] = None
    priority: str = "MEDIUM"
    progress: int = 0  # 0..100
    created_at: datetime = field(default_factory=datetime.now)
    history: List[Dict] = field(default_factory=list)  # list of {"timestamp", "progress", "comment"}

@dataclass
class ProjectObj:
    name: str
    deadline: Optional[date] = None
    tasks: List[TaskItem] = field(default_factory=list)
    notifications: List[Dict] = field(default_factory=list)  # {"timestamp", "author", "text"}
    created_by: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

class TaskManagerHeap:
    def __init__(self):
        self.all_tasks = []
        self.urgent = []
    def add_task(self, task: TaskItem):
        self.all_tasks.append(task)
        priority_map = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
        p_val = -priority_map.get(task.priority, 2)
        heapq.heappush(self.urgent, (p_val, datetime.now(), task))

# ------------------------------
# Streamlit app initialization
# ------------------------------

st.set_page_config(page_title="MiniJira", layout="wide")
# st.title("MiniJira")

# Session initialization
if "profiles" not in st.session_state:
    st.session_state.profiles = LinkedListSimple()  # simple storage of profile dicts

if "projects" not in st.session_state:
    st.session_state.projects = []  # List[ProjectObj]

if "task_manager" not in st.session_state:
    st.session_state.task_manager = TaskManagerHeap()

if "backend" not in st.session_state:
    st.session_state.backend = MessagingBackend()

if "current_user" not in st.session_state:
    st.session_state.current_user = None  # User object from MessagingBackend

# ensure chat selection placeholder exists
if "selected_chat_user" not in st.session_state:
    st.session_state.selected_chat_user = None

# helpers
def create_profile_and_user(username: str, password: str, email: str, role: str, avatar: str = "👤"):
    # create in messaging backend (so messaging works) and also add to profiles
    created = st.session_state.backend.create_user(username, password, email, avatar, role)
    if created:
        st.session_state.profiles.add({
            "username": username,
            "email": email,
            "role": role,
            "user_id": created.user_id,
            "avatar": avatar
        })
    return created

def get_profile_list():
    return st.session_state.profiles.get_all()

def find_profile_by_username(username: str):
    for p in st.session_state.profiles.get_all():
        if p["username"] == username:
            return p
    return None

def find_user_by_username(username: str):
    uid = st.session_state.backend.username_index.get(username)
    return st.session_state.backend.users.get(uid) if uid else None

def project_to_dataframe(project: ProjectObj):
    rows = []
    for t in project.tasks:
        rows.append({
            "project": project.name,
            "task": t.name,
            "assigned_to": t.assigned_to or "",
            "priority": t.priority,
            "progress": t.progress,
            "created_at": t.created_at
        })
    return pd.DataFrame(rows)

def generate_csv_report(project: ProjectObj) -> bytes:
    df = project_to_dataframe(project)
    towrite = io.StringIO()
    df.to_csv(towrite, index=False)
    return towrite.getvalue().encode()

# ------------------------------
# Sidebar navigation + Authentication
# ------------------------------

menu = st.sidebar.radio("Navigate", ["Home", "Register", "Login", "Projects", "Messaging", "Admin Panel", "Logout"])


# -- Register
if menu == "Register":
    st.header("Create Account / Register")
    username = st.text_input("Username", key="reg_username")
    password = st.text_input("Password", type="password", key="reg_password")
    email = st.text_input("Email", key="reg_email")
    role = st.selectbox("Role", ["Admin", "Developer", "Client"], key="reg_role")
    avatar = st.selectbox("Avatar", ["👤", "👩", "👨", "👩‍💼", "🧑"], index=0)
    if st.button("Register"):
        if not (username and password and email):
            st.warning("Fill all fields.")
        else:
            if username in st.session_state.backend.username_index:
                st.error("Username already exists.")
            else:
                user = create_profile_and_user(username, password, email, role, avatar)
                if user:
                    st.success(f"User '{username}' created. You can login now.")
                else:
                    st.error("Failed to create user.")

# -- Login
elif menu == "Login":
    st.header("Login")
    login_user = st.text_input("Username", key="login_username")
    login_password = st.text_input("Password", type="password", key="login_password")
    if st.button("Login"):
        user = st.session_state.backend.authenticate_user(login_user, login_password)
        if user:
            st.session_state.current_user = user
            st.success(f"Welcome, {user.username} ({user.role})")
            time.sleep(0.3)
            st.rerun()
        else:
            st.error("Invalid credentials.")

# -- Logout
elif menu == "Logout":
    if st.button("Confirm logout"):
        st.session_state.current_user = None
        st.info("Logged out.")
        st.rerun()

    else:
        st.write("Press confirm to logout.")

# -- Home (basic info)
elif menu == "Home":
    st.header("Welcome to the Project Management System")
    st.markdown("---")
    st.subheader("Demo profiles (quick login)")
    users = st.session_state.backend.get_all_users()
    cols = st.columns(3)
    for i, u in enumerate(users):
        with cols[i % 3]:
            st.markdown(f"### {u.avatar} {u.username}")
            st.caption(f"{u.email} • {u.role}")
            if st.button(f"Login as {u.username}", key=f"quick_{u.user_id}"):
                st.session_state.current_user = u
                st.success(f"Logged in as {u.username}")
                time.sleep(0.2)
                st.rerun()


# ------------------------------
# Projects page (role-aware)
# ------------------------------
elif menu == "Projects":
    if st.session_state.current_user is None:
        st.info("Please login to view projects.")
    else:
        user = st.session_state.current_user
        st.header(f"Projects — {user.avatar} {user.username} ({user.role})")

        # Admin: create project
        if user.role == "Admin":
            st.subheader("Create Project")
            with st.form("create_project_form"):
                pname = st.text_input("Project name")
                pdeadline = st.date_input("Deadline (optional)", value=None)
                submit_proj = st.form_submit_button("Create Project")
                if submit_proj:
                    if not pname.strip():
                        st.warning("Enter a name.")
                    else:
                        p = ProjectObj(name=pname.strip(), deadline=pdeadline if pdeadline else None, created_by=user.username)
                        st.session_state.projects.append(p)
                        st.success(f"Project '{pname}' created.")
                        st.rerun()


        # Show projects
        st.divider()
        if not st.session_state.projects:
            st.info("No projects yet.")
        else:
            for idx, proj in enumerate(st.session_state.projects):
                with st.expander(f"📁 {proj.name}  (Deadline: {proj.deadline or 'No deadline'})", expanded=False):
                    st.write(f"Created by: {proj.created_by} • Created at: {proj.created_at.strftime('%Y-%m-%d %H:%M')}")
                    # Notifications
                    st.subheader("Notifications")
                    if proj.notifications:
                        for n in reversed(proj.notifications):
                            st.write(f"- [{n['timestamp'].strftime('%Y-%m-%d %H:%M')}] **{n['author']}**: {n['text']}")
                    else:
                        st.caption("No notifications yet.")

                    # Admin can add notification
                    if user.role == "Admin":
                        txt = st.text_area("Add Notification", key=f"notif_{idx}", height=80)
                        if st.button("Post Notification", key=f"post_notif_{idx}"):
                            if txt.strip():
                                proj.notifications.append({"timestamp": datetime.now(), "author": user.username, "text": txt.strip()})
                                st.success("Notification posted.")
                                st.rerun()
                            else:
                                st.warning("Type a notification.")

                    st.divider()
                    # Task management area: Admin can add tasks; Developer can update assigned tasks; Client can view
                    st.subheader("Tasks")
                    if proj.tasks:
                        # Display table and chart
                        df = project_to_dataframe(proj)
                        if not df.empty:
                            st.table(df[["task", "assigned_to", "priority", "progress"]])
                            # Show simple progress bar per task
                            st.subheader("Progress Overview")
                            perf = df.groupby("task").progress.max()
                            st.bar_chart(perf)  # simple visualization
                    else:
                        st.info("No tasks for this project.")

                    # Admin: add task
                    if user.role == "Admin":
                        with st.form(f"add_task_form_{idx}"):
                            tname = st.text_input("Task name", key=f"tname_{idx}")

                            # FILTER ONLY DEVELOPERS
                            members = [
                                p["username"]
                                for p in st.session_state.profiles.get_all()
                                if p["role"] == "Developer"
                            ]

                            assignee = st.selectbox("Assign to", ["Unassigned"] + members, key=f"ass_{idx}")
                            priority = st.selectbox("Priority", ["HIGH", "MEDIUM", "LOW"], key=f"prio_{idx}")

                            submit_task = st.form_submit_button("Add Task")
                            if submit_task:
                                if not tname.strip():
                                    st.warning("Enter task name.")
                                else:
                                    t = TaskItem(
                                        name=tname.strip(),
                                        assigned_to=(None if assignee == "Unassigned" else assignee),
                                        priority=priority
                                    )
                                    proj.tasks.append(t)
                                    st.session_state.task_manager.add_task(t)
                                    st.success("Task added.")
                                    st.rerun()

                    # Developer: view & update assigned tasks
                    if user.role == "Developer":
                        my_tasks = [t for t in proj.tasks if t.assigned_to == user.username]
                        st.subheader("My Assigned Tasks")
                        if not my_tasks:
                            st.info("No tasks assigned to you in this project.")
                        else:
                            for ti, t in enumerate(my_tasks):
                                st.markdown(f"**{t.name}**  — Priority: {t.priority}")
                                st.write(f"Progress: {t.progress}%")
                                # Show history comments if any
                                if t.history:
                                    with st.expander("History"):
                                        for h in reversed(t.history):
                                            st.write(f"- {h['timestamp'].strftime('%Y-%m-%d %H:%M')} • {h.get('comment','')} • {h['progress']}%")
                                # Update controls
                                newprog = st.slider(f"Set progress for '{t.name}'", min_value=0, max_value=100, value=t.progress, key=f"prog_{idx}_{ti}")
                                comment = st.text_input(f"Comment (optional)", key=f"comm_{idx}_{ti}")
                                if st.button(f"Update Progress - {t.name}", key=f"upd_{idx}_{ti}"):
                                    t.progress = newprog
                                    t.history.append({"timestamp": datetime.now(), "progress": newprog, "comment": comment})
                                    st.success("Progress updated.")
                                    st.rerun()

                    # Client: view-only summary + download report
                    if user.role == "Client":
                        st.subheader("Project Status (Client view)")
                        if proj.tasks:
                            df = project_to_dataframe(proj)
                            overall = int(df.progress.mean()) if not df.empty else 0
                            st.metric("Overall Progress", f"{overall}%")
                            st.bar_chart(df.groupby("task").progress.max())
                        else:
                            st.info("No tasks yet.")

                    # All roles: download CSV report for this project
                    st.divider()
                    st.subheader("Reports")
                    csv_bytes = generate_csv_report(proj)
                    st.download_button(label="Download CSV Report", data=csv_bytes, file_name=f"{proj.name}_report.csv", mime="text/csv")

# ------------------------------
# Admin Panel (extra management view)
# ------------------------------
elif menu == "Admin Panel":
    if st.session_state.current_user is None:
        st.info("Please login as Admin to access Admin Panel.")
    elif st.session_state.current_user.role != "Admin":
        st.error("Only Admin users can access this panel.")
    else:
        st.header("Admin Panel — manage projects & users")
        user = st.session_state.current_user
        st.subheader("All Projects")
        if not st.session_state.projects:
            st.info("No projects.")
        else:
            for i, p in enumerate(st.session_state.projects):
                st.markdown(f"### {p.name}  (Deadline: {p.deadline})")
                st.write(f"Tasks: {len(p.tasks)}  • Notifications: {len(p.notifications)}")
                if st.button(f"Delete project {p.name}", key=f"delproj_{i}"):
                    st.session_state.projects.pop(i)
                    st.success("Deleted.")
                    st.rerun()

        st.divider()
        st.subheader("All Users")
        users = st.session_state.backend.get_all_users()

        for u in users:
            st.write(f"- {u.avatar} {u.username} ({u.role}) — {u.email}")

            # Admin should NOT be allowed to delete himself
            if u.user_id == st.session_state.current_user.user_id:
                st.warning("You cannot remove yourself, as you are the Admin!.")
                continue

            # Other users can be removed normally
            if st.button(f"Remove {u.username}", key=f"rm_{u.user_id}"):
                st.session_state.backend.users.pop(u.user_id, None)
                st.session_state.backend.username_index.pop(u.username, None)
                st.success(f"Removed {u.username}.")
                st.rerun()


# ------------------------------
# Messaging page (UPDATED — safe rerun implementation)
# ------------------------------
elif menu == "Messaging":
    if st.session_state.current_user is None:
        st.info("Please login to use messaging.")
    else:
        backend = st.session_state.backend
        current_user = st.session_state.current_user
        st.header(f"Messaging — {current_user.avatar} {current_user.username}")

        col1, col2 = st.columns([1, 2])

        # -----------------------------
        # LEFT SIDE — USERS
        # -----------------------------
        with col1:
            st.subheader("Users")
            users = backend.get_all_users(exclude_user_id=current_user.user_id)

            for u in users:
                msg_count = len(backend.get_messages(current_user.user_id, u.user_id))

                if st.button(f"{u.avatar} {u.username} ({msg_count})", key=f"msgbtn_{u.user_id}"):
                    st.session_state.selected_chat_user = u
                    st.session_state.refresh_chat = True    # trigger rerun

        st.divider()

        if current_user.role == "Admin":
            if st.checkbox("Show Quick Profile Debug"):
                st.subheader("Quick Profile")
                st.write(current_user.to_dict())

        # -----------------------------
        # RIGHT SIDE — CHAT WINDOW
        # -----------------------------
        with col2:
            sel = st.session_state.selected_chat_user

            if not sel:
                st.info("Select a user on the left to start chatting.")

            else:
                st.subheader(f"Chat with {sel.avatar} {sel.username}")

                messages = backend.get_messages(current_user.user_id, sel.user_id)

                chat_container = st.container()
                with chat_container:
                    for m in messages:
                        time_str = m.timestamp.strftime("%Y-%m-%d %H:%M:%S")

                        if m.sender_id == current_user.user_id:
                            st.markdown(
                                f"""
                                <div style="text-align: right; margin: 6px 0;">
                                    <div style="display:inline-block; max-width:75%; padding:8px 12px;
                                    border-radius:12px; background:#DCF8C6;">
                                        <div style="font-size:0.95em;">{m.content}</div>
                                        <div style="font-size:0.7em; color:gray; margin-top:6px;">{time_str}</div>
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )
                        else:
                            st.markdown(
                                f"""
                                <div style="text-align: left; margin: 6px 0;">
                                    <div style="display:inline-block; max-width:75%; padding:8px 12px;
                                    border-radius:12px; background:#F1F0F0;">
                                        <div style="font-size:0.95em;"><b>{sel.username}</b>: {m.content}</div>
                                        <div style="font-size:0.7em; color:gray; margin-top:6px;">{time_str}</div>
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                st.write("---")

                # ---------------------------
                # Setup session_state keys
                # ---------------------------
                if "msg_input" not in st.session_state:
                    st.session_state.msg_input = ""

                if "refresh_chat" not in st.session_state:
                    st.session_state.refresh_chat = False

                if "_msg_warn" not in st.session_state:
                    st.session_state._msg_warn = False

                # ---------------------------
                # SEND MESSAGE CALLBACK (NO RERUN HERE!)
                # ---------------------------
                def _send_message():
                    txt = st.session_state.msg_input.strip()

                    if not txt:
                        st.session_state._msg_warn = True
                        return

                    backend.send_message(current_user.user_id, sel.user_id, txt)
                    st.session_state.msg_input = ""
                    st.session_state._msg_warn = False
                    st.session_state.refresh_chat = True  # trigger rerun

                # Input box
                st.text_input("Type message", key="msg_input", placeholder="Write a message...")

                # Warning if empty
                if st.session_state._msg_warn:
                    st.warning("Please type a message before sending.")

                # SEND button
                st.button("Send", on_click=_send_message)

        # ---------------------------
        # SAFE RERUN OUTSIDE CALLBACK
        # ---------------------------
        if st.session_state.get("refresh_chat", False):
            st.session_state.refresh_chat = False
            st.rerun()

# End main menu

