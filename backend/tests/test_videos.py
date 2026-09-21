import io


def get_auth_token(client, email="videouser@example.com", username="videouser"):
    """Helper to register and login a user and return token."""
    client.post("/auth/register", json={
        "username": username,
        "email": email,
        "password": "password123"
    })
    resp = client.post("/auth/login", json={
        "email": email,
        "password": "password123"
    })
    return resp.json()["access_token"]


def test_upload_video_success(client):
    """Test successful video upload with valid MP4 payload."""
    token = get_auth_token(client)
    fake_video_content = b"fake-mp4-video-content-header-and-frames" * 50

    response = client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {token}"},
        data={"title": "My Test Video"},
        files={"file": ("test.mp4", io.BytesIO(fake_video_content), "video/mp4")}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "Video uploaded successfully"
    assert data["video"]["title"] == "My Test Video"
    assert data["video"]["filename"] == "test.mp4"
    assert data["video"]["size"] == len(fake_video_content)
    assert "storage_key" in data["video"]


def test_upload_unsupported_format(client):
    """Test rejection of non-video file formats."""
    token = get_auth_token(client, email="badext@example.com", username="badext")
    response = client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {token}"},
        data={"title": "Malicious script"},
        files={"file": ("exploit.exe", io.BytesIO(b"executable"), "application/octet-stream")}
    )
    assert response.status_code == 400
    assert "Unsupported video format" in response.json()["detail"]


def test_list_videos(client):
    """Test listing user videos."""
    token = get_auth_token(client, email="lister@example.com", username="lister")
    # Upload one video
    client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {token}"},
        data={"title": "Listable Video"},
        files={"file": ("demo.mp4", io.BytesIO(b"sample data"), "video/mp4")}
    )

    response = client.get("/videos", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    videos = response.json()
    assert len(videos) == 1
    assert videos[0]["title"] == "Listable Video"


def test_get_video_by_id(client):
    """Test retrieving video metadata by ID."""
    token = get_auth_token(client, email="getter@example.com", username="getter")
    up_resp = client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {token}"},
        data={"title": "Inspectable Video"},
        files={"file": ("demo.mp4", io.BytesIO(b"sample data"), "video/mp4")}
    )
    video_id = up_resp.json()["video"]["id"]

    response = client.get(f"/videos/{video_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["id"] == video_id
    assert response.json()["title"] == "Inspectable Video"


def test_stream_video_full(client):
    """Test streaming video without Range header returns HTTP 200."""
    token = get_auth_token(client, email="streamer@example.com", username="streamer")
    payload = b"0123456789abcdefghijklmnopqrstuvwxyz"
    up_resp = client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {token}"},
        data={"title": "Stream Video"},
        files={"file": ("stream.mp4", io.BytesIO(payload), "video/mp4")}
    )
    video_id = up_resp.json()["video"]["id"]

    response = client.get(f"/videos/{video_id}/stream", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.content == payload
    assert response.headers["accept-ranges"] == "bytes"
    assert response.headers["content-length"] == str(len(payload))


def test_stream_video_range_request(client):
    """Test streaming video with Range header returns HTTP 206 Partial Content."""
    token = get_auth_token(client, email="rangeuser@example.com", username="rangeuser")
    payload = b"0123456789abcdefghijklmnopqrstuvwxyz"  # 36 bytes
    up_resp = client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {token}"},
        data={"title": "Range Video"},
        files={"file": ("range.mp4", io.BytesIO(payload), "video/mp4")}
    )
    video_id = up_resp.json()["video"]["id"]

    # Request bytes 0 to 9 (10 bytes total)
    headers = {
        "Authorization": f"Bearer {token}",
        "Range": "bytes=0-9"
    }
    response = client.get(f"/videos/{video_id}/stream", headers=headers)
    assert response.status_code == 206
    assert response.content == b"0123456789"
    assert response.headers["content-range"] == f"bytes 0-9/{len(payload)}"
    assert response.headers["content-length"] == "10"


def test_stream_video_with_query_token(client):
    """Test streaming video using ?token=<jwt> for HTML5 video player tag."""
    token = get_auth_token(client, email="html5@example.com", username="html5")
    payload = b"html5-video-data-stream"
    up_resp = client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {token}"},
        data={"title": "HTML5 Video"},
        files={"file": ("html5.mp4", io.BytesIO(payload), "video/mp4")}
    )
    video_id = up_resp.json()["video"]["id"]

    response = client.get(f"/videos/{video_id}/stream?token={token}")
    assert response.status_code == 200
    assert response.content == payload


def test_unauthorized_delete(client):
    """Verify that a user cannot delete another user's video (HTTP 403)."""
    user1_token = get_auth_token(client, email="owner@example.com", username="owner")
    user2_token = get_auth_token(client, email="hacker@example.com", username="hacker")

    up_resp = client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {user1_token}"},
        data={"title": "Owner's Private Video"},
        files={"file": ("private.mp4", io.BytesIO(b"secret bytes"), "video/mp4")}
    )
    video_id = up_resp.json()["video"]["id"]

    # User 2 attempts to delete User 1's video
    del_resp = client.delete(f"/videos/{video_id}", headers={"Authorization": f"Bearer {user2_token}"})
    assert del_resp.status_code == 403
    assert "You do not have permission to delete this video" in del_resp.json()["detail"]


def test_authorized_delete_success(client):
    """Verify that the video owner can successfully delete their video."""
    token = get_auth_token(client, email="deleter@example.com", username="deleter")
    up_resp = client.post(
        "/videos/upload",
        headers={"Authorization": f"Bearer {token}"},
        data={"title": "To Be Deleted"},
        files={"file": ("delete_me.mp4", io.BytesIO(b"throwaway bytes"), "video/mp4")}
    )
    video_id = up_resp.json()["video"]["id"]

    del_resp = client.delete(f"/videos/{video_id}", headers={"Authorization": f"Bearer {token}"})
    assert del_resp.status_code == 200
    assert del_resp.json()["message"] == "Video successfully deleted"

    # Confirm video is now gone from database
    get_resp = client.get(f"/videos/{video_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_resp.status_code == 404
