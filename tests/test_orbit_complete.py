"""
Consolidated Test Suite for Orbit/MindLab
- Pytest-compatible
- Uses mocks to avoid real external calls (OpenAI, web APIs, email providers, YouTube)
"""

import types
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Core imports
from Orbit_core.config.settings import Settings
from Orbit_core.llm.router import LLMRouter
from Orbit_core.intent.source_selector import SourceSelector
from Orbit_core.actions.wikipedia import WikipediaAction
from Orbit_core.actions.weather import WeatherAction
from Orbit_core.actions.email_voice_assistant import EmailVoiceAssistant
from Orbit_core.actions.youtube_music import YouTubeMusicService


# =========================
# Fixtures
# =========================

@pytest.fixture
def settings():
    return Settings()


@pytest.fixture
def selector(settings):
    # Use a real LLMRouter but we'll patch its generate method in relevant tests
    llm = LLMRouter(settings)
    sel = SourceSelector(llm, settings)
    return sel


# =========================
# Core
# =========================

def test_settings_loading(settings):
    # Basic sanity checks
    assert isinstance(settings.ASSISTANT_NAME, str)
    assert Path(settings.DB_PATH).exists() or Path(settings.DB_PATH).parent.exists()
    assert isinstance(settings.OPENAI_MODEL, str)


def test_llmrouter_initialization(settings):
    # Should initialize without throwing; openai client may be None if no key
    router = LLMRouter(settings)
    assert hasattr(router, 'generate')


# =========================
# SourceSelector intent classification
# =========================

@pytest.mark.parametrize(
    "query,expected",
    [
        ("play music", "youtube_music"),
        ("remember my name is Dev", "memory_core"),
        ("what do you remember about me?", "memory_core"),
        ("log that I drank 500ml of water", "health"),
        ("check emails", "email_voice"),
        ("priority email rules", "communication"),
        ("translate hello to spanish", "translation"),
        ("predict next task", "productivity_ai"),
        ("organize documents by type", "document_processor"),
        ("track screen time", "screen_time_tracker"),
        ("take a screenshot", "advanced_desktop"),
        ("open notepad", "desktop"),
        ("what is the weather in London?", "weather"),
        ("who is Albert Einstein", "wikipedia"),
        ("what is 5 + 5", "llm"),
        ("remind me to drink water at 5 pm", "schedule"),
    ],
)
def test_classify_intent_all(selector, query, expected):
    assert selector.classify_intent(query) == expected


# =========================
# LLM Handlers: Memory & Health
# =========================

def _mock_streaming_json(json_obj: dict):
    # Helper to create a generator that yields a JSON string in chunks
    payload = str(json_obj).replace("'", '"')
    def _gen():
        # yield in two chunks to simulate streaming
        mid = len(payload) // 2
        yield payload[:mid]
        yield payload[mid:]
    return _gen()


def test_handle_llm_memory_store_calls_memory(selector):
    # Patch LLM to return a store command
    with patch.object(selector.llm, 'generate', return_value=_mock_streaming_json({
        "action": "store",
        "category": "user_facts",
        "key": "car_color",
        "value": "blue"
    })) as _gen_mock:
        # Patch memory core methods to observe calls
        selector.memory_core.remember = MagicMock(return_value="Stored: car_color: blue")
        out = ''.join(list(selector._handle_llm_memory("remember that my car is blue")))
        selector.memory_core.remember.assert_called_once_with("default_user", "user_facts", "car_color", "blue")
        assert "Stored" in out


def test_handle_llm_memory_retrieve_calls_memory(selector):
    with patch.object(selector.llm, 'generate', return_value=_mock_streaming_json({
        "action": "retrieve",
        "category": "user_facts",
        "key": "car_color",
        "value": None
    })):
        selector.memory_core.recall = MagicMock(return_value="car_color: blue")
        out = ''.join(list(selector._handle_llm_memory("what is my car color?")))
        selector.memory_core.recall.assert_called_once_with("default_user", "user_facts", "car_color")
        assert "blue" in out


def test_handle_llm_memory_delete_calls_memory(selector):
    with patch.object(selector.llm, 'generate', return_value=_mock_streaming_json({
        "action": "delete",
        "category": "user_facts",
        "key": "car_color",
        "value": None
    })):
        selector.memory_core.forget = MagicMock(return_value="Forgot car_color")
        out = ''.join(list(selector._handle_llm_memory("forget my car color")))
        selector.memory_core.forget.assert_called_once_with("default_user", "user_facts", "car_color")
        assert "Forgot" in out


def test_handle_llm_health_log_water_calls_productivity(selector):
    with patch.object(selector.llm, 'generate', return_value=_mock_streaming_json({
        "action": "log_water",
        "value_num": 500,
        "value_str": None
    })):
        selector.productivity_ai.log_water = MagicMock(return_value="Logged 500ml")
        out = ''.join(list(selector._handle_llm_health("I drank 500ml of water")))
        selector.productivity_ai.log_water.assert_called_once_with(amount_ml=500)
        assert "Logged" in out


def test_handle_llm_health_log_sleep_calls_productivity(selector):
    with patch.object(selector.llm, 'generate', return_value=_mock_streaming_json({
        "action": "log_sleep",
        "value_num": 8.0,
        "value_str": None
    })):
        selector.productivity_ai.log_sleep = MagicMock(return_value="Logged 8 hours")
        out = ''.join(list(selector._handle_llm_health("I slept for 8 hours")))
        selector.productivity_ai.log_sleep.assert_called_once_with(hours=8.0)
        assert "Logged" in out


def test_handle_llm_health_log_exercise_calls_productivity(selector):
    with patch.object(selector.llm, 'generate', return_value=_mock_streaming_json({
        "action": "log_exercise",
        "value_num": 30,
        "value_str": "running"
    })):
        selector.productivity_ai.log_exercise = MagicMock(return_value="Logged running for 30 minutes")
        out = ''.join(list(selector._handle_llm_health("I went for a 30 minute run")))
        selector.productivity_ai.log_exercise.assert_called_once_with(exercise_type="running", duration_minutes=30)
        assert "Logged" in out


def test_handle_llm_health_get_summary_calls_productivity(selector):
    with patch.object(selector.llm, 'generate', return_value=_mock_streaming_json({
        "action": "get_summary",
        "value_num": None,
        "value_str": None
    })):
        selector.productivity_ai.get_health_summary = MagicMock(return_value="Health Summary")
        out = ''.join(list(selector._handle_llm_health("what's my health summary?")))
        selector.productivity_ai.get_health_summary.assert_called_once()
        assert "Summary" in out


# =========================
# Actions: Wikipedia
# =========================

def test_wikipedia_search_mocked(settings):
    wiki = WikipediaAction(settings)
    # Mock requests.get to return fake search and summary
    with patch('Orbit_core.actions.wikipedia.requests.get') as mock_get:
        # First call: search results
        mock_resp_search = MagicMock()
        mock_resp_search.json.return_value = {
            "query": {"search": [{"title": "Albert Einstein"}]}
        }
        mock_resp_search.raise_for_status.return_value = None
        # Second call: page extract
        mock_resp_summary = MagicMock()
        mock_resp_summary.json.return_value = {
            "query": {"pages": {"123": {"extract": "Albert Einstein was a theoretical physicist."}}}
        }
        mock_resp_summary.raise_for_status.return_value = None

        mock_get.side_effect = [mock_resp_search, mock_resp_summary]
        result = wiki.search("Albert Einstein")
        assert "According to Wikipedia" in result


# =========================
# Actions: Weather
# =========================

def test_weather_action_mocked(settings):
    weather = WeatherAction(settings)
    with patch.object(weather, 'get_coordinates', return_value={
        'lat': 51.5074, 'lon': -0.1278, 'name': 'London', 'country': 'UK'
    }):
        with patch('Orbit_core.actions.weather.requests.get') as mock_get:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {
                "current": {
                    "temperature_2m": 18.5,
                    "relative_humidity_2m": 60,
                    "wind_speed_10m": 10,
                    "weather_code": 1
                }
            }
            mock_get.return_value = mock_resp
            result = weather.get_weather("London")
            assert "Weather in London, UK" in result


# =========================
# Actions: Email Voice Assistant
# =========================

def test_email_voice_assistant_check_emails(settings):
    # Mock CommunicationService
    mock_comm = MagicMock()
    mock_comm.read_emails.return_value = [
        {"from_name": "Alice", "subject": "Hello", "priority": "normal"},
        {"from_name": "Bob", "subject": "Update", "priority": "high"},
    ]
    eva = EmailVoiceAssistant(mock_comm, llm_router=MagicMock(), settings=settings)
    resp = eva.process_voice_command("read my emails")
    assert "You have" in resp


# =========================
# Actions: YouTube Music (via SourceSelector)
# =========================

def test_youtube_music_routing(selector):
    # Patch process_command to avoid hitting ytmusicapi
    selector.youtube_music.process_command = MagicMock(return_value="YTMusic handled")
    out = ''.join(list(selector.process("play music", context=None)))
    assert "YTMusic" in out
