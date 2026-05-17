import streamlit as st
import requests
from datetime import datetime

# ──────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────
API_BASE = "http://localhost:8000"

st.set_page_config(
    page_title="MediaShare",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# CUSTOM CSS — dark, modern look
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Dark background */
.stApp { background-color: #0f1117; color: #e2e8f0; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1d27 0%, #12141c 100%);
    border-right: 1px solid #2d3048;
}

/* Cards */
.post-card {
    background: linear-gradient(135deg, #1e2130 0%, #252840 100%);
    border: 1px solid #2d3048;
    border-radius: 16px;
    padding: 0;
    margin-bottom: 24px;
    overflow: hidden;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.post-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(99,102,241,0.15);
}
.post-image { width: 100%; border-radius: 0; display: block; }
.post-meta {
    padding: 16px;
}
.post-caption {
    font-size: 15px;
    font-weight: 500;
    color: #e2e8f0;
    margin: 0 0 8px 0;
}
.post-owner {
    font-size: 13px;
    color: #818cf8;
    font-weight: 600;
}
.post-time {
    font-size: 12px;
    color: #64748b;
    margin-top: 4px;
}

/* Auth forms */
.auth-box {
    background: #1e2130;
    border: 1px solid #2d3048;
    border-radius: 16px;
    padding: 32px;
    max-width: 420px;
    margin: 40px auto;
}

/* Pill badge */
.badge {
    display: inline-block;
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white;
    padding: 3px 10px;
    border-radius: 99px;
    font-size: 12px;
    font-weight: 600;
}

/* Success / error banners */
.success-banner {
    background: #14532d;
    border: 1px solid #16a34a;
    color: #86efac;
    padding: 12px 16px;
    border-radius: 10px;
    margin: 8px 0;
}
.error-banner {
    background: #450a0a;
    border: 1px solid #dc2626;
    color: #fca5a5;
    padding: 12px 16px;
    border-radius: 10px;
    margin: 8px 0;
}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# SESSION STATE HELPERS
# ──────────────────────────────────────────────
def is_logged_in() -> bool:
    return bool(st.session_state.get("token"))

def auth_headers() -> dict:
    return {"Authorization": f"Bearer {st.session_state['token']}"}

def logout():
    for key in ["token", "user_email", "user_id"]:
        st.session_state.pop(key, None)
    st.rerun()


# ──────────────────────────────────────────────
# API CALL HELPERS
# ──────────────────────────────────────────────
def api_register(email: str, password: str):
    return requests.post(f"{API_BASE}/register", json={"email": email, "password": password})

def api_login(email: str, password: str):
    # OAuth2PasswordRequestForm expects form-encoded data with field name "username"
    return requests.post(
        f"{API_BASE}/login",
        data={"username": email, "password": password},
    )

def api_me():
    return requests.get(f"{API_BASE}/users/me", headers=auth_headers())

def api_feed(limit=12, skip=0):
    return requests.get(f"{API_BASE}/feed", params={"limit": limit, "skip": skip})

def api_upload(caption: str, file_bytes: bytes, filename: str):
    return requests.post(
        f"{API_BASE}/upload",
        headers=auth_headers(),
        data={"caption": caption},
        files={"file": (filename, file_bytes)},
    )

def api_delete(post_id: str):
    return requests.delete(f"{API_BASE}/posts/{post_id}", headers=auth_headers())


# ──────────────────────────────────────────────
# SIDEBAR — Auth & Navigation
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎬 MediaShare")
    st.markdown("---")

    if is_logged_in():
        st.markdown(f"**Logged in as**")
        st.markdown(f"<span class='badge'>{st.session_state.get('user_email', 'User')}</span>", unsafe_allow_html=True)
        st.markdown("")
        page = st.radio("Navigate", ["🏠 Feed", "➕ Upload Post", "👤 My Profile"], label_visibility="collapsed")
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            logout()
    else:
        page = "auth"
        tab = st.radio("", ["Login", "Register"], horizontal=True)

    st.markdown("---")
    st.markdown("<small style='color:#475569'>FastAPI + ImageKit Project</small>", unsafe_allow_html=True)


# ══════════════════════════════════════════════
# PAGE: AUTH (Login / Register)
# ══════════════════════════════════════════════
if not is_logged_in():
    st.markdown("<h1 style='text-align:center;color:#818cf8;margin-bottom:4px'>🎬 MediaShare</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:#64748b;margin-bottom:32px'>A photo & video sharing app built with FastAPI</p>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        if tab == "Login":
            st.markdown("### 🔑 Login")
            with st.form("login_form"):
                email = st.text_input("Email", placeholder="you@example.com")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                submitted = st.form_submit_button("Login", use_container_width=True, type="primary")

            if submitted:
                if not email or not password:
                    st.error("Please fill in all fields.")
                else:
                    with st.spinner("Logging in..."):
                        res = api_login(email, password)
                    if res.status_code == 200:
                        data = res.json()
                        st.session_state["token"] = data["access_token"]
                        # Fetch user details
                        me_res = api_me()
                        if me_res.status_code == 200:
                            me = me_res.json()
                            st.session_state["user_email"] = me["email"]
                            st.session_state["user_id"] = me["id"]
                        st.success("Logged in! Redirecting...")
                        st.rerun()
                    else:
                        detail = res.json().get("detail", "Login failed")
                        st.error(f"❌ {detail}")

        else:  # Register
            st.markdown("### 🆕 Create Account")
            with st.form("register_form"):
                email = st.text_input("Email", placeholder="you@example.com")
                password = st.text_input("Password", type="password", placeholder="Min 8 characters")
                submitted = st.form_submit_button("Register", use_container_width=True, type="primary")

            if submitted:
                if not email or not password:
                    st.error("Please fill in all fields.")
                else:
                    with st.spinner("Creating account..."):
                        res = api_register(email, password)
                    if res.status_code == 200:
                        st.success("✅ Account created! Please login.")
                    else:
                        detail = res.json().get("detail", "Registration failed")
                        st.error(f"❌ {detail}")

    st.stop()  # Don't render anything below if not logged in


# ══════════════════════════════════════════════
# PAGE: FEED
# ══════════════════════════════════════════════
if page == "🏠 Feed":
    st.markdown("## 🏠 Global Feed")
    st.markdown("<p style='color:#64748b'>Latest posts from everyone</p>", unsafe_allow_html=True)

    with st.spinner("Loading feed..."):
        res = api_feed(limit=12)

    if res.status_code != 200:
        st.error("Failed to load feed. Is the API running?")
        st.stop()

    posts = res.json()

    if not posts:
        st.info("No posts yet. Be the first to upload! ➕")
    else:
        # 3-column grid
        cols = st.columns(3, gap="medium")
        for i, post in enumerate(posts):
            with cols[i % 3]:
                # Format time
                try:
                    dt = datetime.fromisoformat(post["created_at"])
                    time_str = dt.strftime("%b %d, %Y · %H:%M")
                except Exception:
                    time_str = post["created_at"]

                owner_email = post.get("owner", {}).get("email", "unknown")
                is_mine = post.get("owner_id") == st.session_state.get("user_id")
                media_type = post.get("media_type", "image")

                # Card header (meta info)
                st.markdown(f"""
                <div class="post-card">
                    <div class="post-meta">
                        <p class="post-caption">{post['caption']}</p>
                        <p class="post-owner">{'🎬' if media_type == 'video' else '🖼️'} @{owner_email.split('@')[0]}</p>
                        <p class="post-time">🕐 {time_str}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Render image or video depending on media_type
                if media_type == "video":
                    st.video(post["image_url"])
                else:
                    st.image(post["image_url"], use_container_width=True)

                # Only show delete if it's the current user's post
                if is_mine:
                    if st.button("🗑️ Delete", key=f"del_{post['id']}", use_container_width=True):
                        with st.spinner("Deleting..."):
                            del_res = api_delete(post["id"])
                        if del_res.status_code == 200:
                            st.success("Post deleted.")
                            st.rerun()
                        else:
                            detail = del_res.json().get("detail", "Delete failed")
                            st.error(f"❌ {detail}")


# ══════════════════════════════════════════════
# PAGE: UPLOAD
# ══════════════════════════════════════════════
elif page == "➕ Upload Post":
    st.markdown("## ➕ Create a New Post")

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("### 📝 Post Details")
        with st.form("upload_form"):
            caption = st.text_area("Caption", placeholder="Write something about your photo or video...", max_chars=300)
            uploaded_file = st.file_uploader(
                "Choose an image or video",
                type=["jpg", "jpeg", "png", "gif", "webp", "mp4", "mov", "avi", "mkv", "webm"]
            )
            submitted = st.form_submit_button("🚀 Upload Post", use_container_width=True, type="primary")

        if submitted:
            if not caption or not uploaded_file:
                st.error("Please add both a caption and a file.")
            else:
                with st.spinner("Uploading to ImageKit..."):
                    file_bytes = uploaded_file.read()
                    res = api_upload(caption, file_bytes, uploaded_file.name)

                if res.status_code == 200:
                    st.success("✅ Post uploaded successfully!")
                    post = res.json()
                    st.balloons()
                    if post.get("media_type") == "video":
                        st.video(post["image_url"])
                    else:
                        st.image(post["image_url"], caption=post["caption"])
                else:
                    detail = res.json().get("detail", "Upload failed")
                    st.error(f"❌ {detail}")

    with col2:
        st.markdown("### 👁️ Preview")
        if uploaded_file is not None:
            file_type = uploaded_file.type or ""
            if file_type.startswith("video/"):
                st.video(uploaded_file)
            else:
                st.image(uploaded_file, caption=caption or "Your photo", use_container_width=True)
        else:
            st.markdown("""
            <div style='border:2px dashed #2d3048;border-radius:16px;padding:60px 20px;text-align:center;color:#475569'>
                <div style='font-size:48px'>🎬</div>
                <p>Your image or video preview will appear here</p>
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════
# PAGE: MY PROFILE
# ══════════════════════════════════════════════
elif page == "👤 My Profile":
    st.markdown("## 👤 My Profile")

    with st.spinner("Fetching your info..."):
        me_res = api_me()

    if me_res.status_code != 200:
        st.error("Could not load profile. Try logging in again.")
    else:
        me = me_res.json()
        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown(f"""
            <div style='background:linear-gradient(135deg,#6366f1,#8b5cf6);border-radius:16px;padding:32px;text-align:center'>
                <div style='font-size:56px'>👤</div>
                <h3 style='margin:8px 0 4px 0;color:white'>{me['email'].split('@')[0]}</h3>
                <p style='color:rgba(255,255,255,0.7);font-size:13px'>{me['email']}</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("### Account Details")
            st.markdown(f"**Email:** `{me['email']}`")
            st.markdown(f"**User ID:** `{me['id']}`")
            st.markdown("**Token Status:** ✅ Active")

        st.markdown("---")
        st.markdown("### 🎬 My Posts")

        # Fetch all posts and filter by current user
        with st.spinner("Loading your posts..."):
            feed_res = api_feed(limit=100)

        if feed_res.status_code == 200:
            all_posts = feed_res.json()
            my_posts = [p for p in all_posts if p.get("owner_id") == me["id"]]

            if not my_posts:
                st.info("You haven't posted anything yet. Go to Upload! ➕")
            else:
                st.markdown(f"<span class='badge'>{len(my_posts)} posts</span>", unsafe_allow_html=True)
                st.markdown("")
                cols = st.columns(3, gap="medium")
                for i, post in enumerate(my_posts):
                    with cols[i % 3]:
                        if post.get("media_type") == "video":
                            st.video(post["image_url"])
                        else:
                            st.image(post["image_url"], use_container_width=True)
                        st.markdown(f"**{post['caption']}**")
                        if st.button("🗑️ Delete", key=f"profile_del_{post['id']}", use_container_width=True):
                            with st.spinner("Deleting..."):
                                del_res = api_delete(post["id"])
                            if del_res.status_code == 200:
                                st.success("Deleted!")
                                st.rerun()
                            else:
                                st.error(del_res.json().get("detail", "Failed"))
