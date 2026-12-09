
from textwrap import dedent
import streamlit as st
from db.db import init_db
import db.db as db
from engine.clue_engine import get_collected_clues
from engine.contradiction import get_caught_contradictions

st.set_page_config(page_title="Dedektif Oyunu", layout="wide")

init_db(seed=False)

# ── Session state başlangıç değerleri ─────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "page" not in st.session_state:
    st.session_state.page = "home"   # "home" | "game" | "end"


# ── Yardımcılar ───────────────────────────────────────────────────────────────
def _row_get(row, key: str, default=None):
    """dict veya sqlite3.Row nesnesinden güvenli şekilde değer okur."""
    if row is None:
        return default
    if isinstance(row, dict):
        return row.get(key, default)
    try:
        if hasattr(row, "keys") and key in row.keys():
            val = row[key]
            return default if val is None else val
    except Exception:
        pass
    return getattr(row, key, default)


def _resolve_suspect_name(suspect_id) -> str:
    """accusation_suspect_id değerini şüpheli adına çevirir; bulamazsa ID döndürür."""
    if not suspect_id:
        return "Bilinmiyor"
    for func_name in ("get_suspect", "get_suspect_by_id"):
        fn = getattr(db, func_name, None)
        if callable(fn):
            try:
                suspect = fn(suspect_id)
                name = _row_get(suspect, "name") or _row_get(suspect, "full_name")
                if name:
                    return str(name)
            except Exception:
                pass
    return str(suspect_id)


def _fetch_caught_contradictions(session_id) -> list:
    """Yakalanan çelişkileri engine.contradiction üzerinden alır."""
    if not session_id:
        return []
    try:
        data = get_caught_contradictions(session_id)
        return list(data) if data else []
    except TypeError:
        try:
            data = get_caught_contradictions(db, session_id)
            return list(data) if data else []
        except Exception as exc:
            st.warning(f"Çelişkiler alınırken hata oluştu: {exc}")
            return []
    except Exception as exc:
        st.warning(f"Çelişkiler alınırken hata oluştu: {exc}")
        return []


# ── Sayfa yönlendirme ─────────────────────────────────────────────────────────
def show_home():
    st.title("Dedektif Oyunu")
    st.subheader("Malikanedeki Son Tablo — Karaca Malikanesi")
    player_name = st.text_input("Adınız")
    if st.button("Oyunu Başlat", disabled=not player_name):
        from engine.session import start_game
        st.session_state.session_id = start_game(player_name)
        st.session_state.page = "game"
        st.rerun()


def show_game():
    # TODO: K5 (ui/room_view.py) ve K6 (ui/suspect_view.py) hazır olunca buraya eklenir
    st.info("Oyun ekranı henüz hazır değil — UI modülleri tamamlandıktan sonra buraya bağlanacak.")
    if st.button("Ana Menüye Dön"):
        st.session_state.page = "home"
        st.session_state.session_id = None
        st.rerun()


def show_end():
    session_id = st.session_state.get("session_id")
    session_row = db.get_session(session_id) if session_id else None

    status = _row_get(session_row, "status", "")
    is_won = status == "won"
    suspect_id = _row_get(session_row, "accusation_suspect_id")
    accused_suspect = _resolve_suspect_name(suspect_id)

    st.markdown(
        "<h1 style='text-align: center;'>📋 Vaka Raporu — Malikanedeki Son Tablo</h1>",
        unsafe_allow_html=True,
    )
    st.divider()

    # 1. Kazanma / Kaybetme Ekranı
    if is_won:
        st.balloons()
        st.success("🎉 **TEBRİKLER DEDEKTİF! GERÇEK KATİLİ YAKALADINIZ.**")
        st.markdown(
            dedent(
                f"""
                ### ⚖️ Adalet Yerini Buldu!
                Suçladığınız kişi: **{accused_suspect}**

                **Kurban:** Selim Karaca
                **Gerçek Katil:** **Aylin Karaca**

                **Olayın Gerçek Yüzü:**
                Kasa şifresi yalnızca Selim Karaca ve kızı Aylin Karaca tarafından biliniyordu.
                Babasının kendisini mirastan men edeceğini öğrenen **Aylin Karaca**, mutfaktaki
                böcek ilacını kahveye karıştırarak **Selim Karaca**'yı zehirledi ve kasadaki
                mektup parçasıyla ilgili izleri gizlemek istedi. Özel şoför ve bahçıvan
                **Murat Çelik** ise cinayetten habersiz şekilde yalnızca tarihi zümrüt broşu
                çalmak için odaya sızmıştı; kahya **Banu Tekin**'in ise cinayetle ilgisi
                yoktur.
                """
            )
        )
    else:
        st.error("❌ **YANLIŞ SUÇLAMA! GERÇEK KATİL MALİKANEDEN KAÇTI.**")
        st.markdown(
            dedent(
                f"""
                ### 🌧️ Dava Başarısız Oldu
                Suçladığınız kişi: **{accused_suspect}**

                **Kurban:** Selim Karaca
                **Gerçek Katil:** **Aylin Karaca**

                **Gerçekte Ne Oldu?**
                Babasının kendisini mirastan men edeceğini öğrenen **Aylin Karaca**, mutfaktaki
                böcek ilacını kahveye karıştırarak **Selim Karaca**'yı zehirledi. **Murat Çelik**
                cinayetten habersizce sadece hırsızlık için odaya girmiş, **Banu Tekin** ise
                saat 23.00'te kahve servisi yaptığını ve koridorda sırılsıklam Murat'ı gördüğünü
                ortaya koymuştu. Yanlış suçlama nedeniyle gerçek katil malikaneden kaçtı.
                """
            )
        )

    st.write("")
    st.subheader("📊 Soruşturma Özeti")

    # 2. Toplanan İpuçları ve Yakalanan Çelişkiler
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🔍 Toplanan Deliller")
        collected_clues = get_collected_clues(session_id) if session_id else []
        if collected_clues:
            for clue in collected_clues:
                clue_title = (
                    _row_get(clue, "title")
                    or _row_get(clue, "name")
                    or "Bilinmeyen İpucu"
                )
                clue_desc = (
                    _row_get(clue, "description")
                    or _row_get(clue, "content")
                    or ""
                )
                if clue_desc:
                    st.markdown(f"- **{clue_title}:** *{clue_desc}*")
                else:
                    st.markdown(f"- **{clue_title}**")
        else:
            st.info("Hiç ipucu toplanmadı.")

    with col2:
        st.markdown("#### ⚡ Yakalanan Çelişkiler")
        contradictions = _fetch_caught_contradictions(session_id)
        if contradictions:
            for item in contradictions:
                if isinstance(item, str):
                    st.markdown(f"- ⚠️ {item}")
                else:
                    detail = (
                        _row_get(item, "explanation")
                        or _row_get(item, "description")
                        or _row_get(item, "title")
                        or "Çelişki yakalandı."
                    )
                    st.markdown(f"- ⚠️ {detail}")
        else:
            st.warning("Hiçbir çelişki yakalanmadı.")

    st.divider()

    # 3. Yeniden Oyna Butonu
    _, col_center2, _ = st.columns([1, 2, 1])
    with col_center2:
        if st.button("🔄 Yeniden Oyna", use_container_width=True, type="primary"):
            st.session_state["session_id"] = None
            st.session_state["page"] = "home"
            st.rerun()


# ── Router ────────────────────────────────────────────────────────────────────
page = st.session_state.page

if page == "home":
    show_home()
elif page == "game":
    show_game()
elif page == "end":
    show_end()
