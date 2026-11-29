import app


def test_home_route(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"<title>Sudoku Game</title>" in response.data


def test_home_route_contains_sudoku_board(client):
    response = client.get("/")

    assert b'id="sudoku-board"' in response.data
