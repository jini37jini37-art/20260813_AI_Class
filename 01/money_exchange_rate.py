import json
import os
import urllib.parse
import urllib.request
from datetime import datetime

import streamlit as st

CURRENCIES = {
    "USD": "미국 달러",
    "JPY": "일본 엔",
    "CNY": "중국 위안",
}


def get_api_key():
    env_api_key = os.environ.get("KOREAEXIM_API_KEY", "").strip()
    if env_api_key:
        return env_api_key
    return st.sidebar.text_input("서울외국환중개 API Key", type="password", key="koreaexim_api_key").strip()


def fetch_fallback_rate(currency_code):
    url = f"https://api.frankfurter.app/latest?from={currency_code}&to=KRW"
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"},
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        data = json.loads(response.read().decode("utf-8"))

    if "rates" not in data or "KRW" not in data["rates"]:
        raise RuntimeError("기본 환율 정보를 가져오지 못했습니다.")

    return float(data["rates"]["KRW"])


def fetch_exchange_rate(currency_code, api_key):
    if api_key:
        search_date = datetime.now().strftime("%Y%m")
        url = (
            "https://www.koreaexim.go.kr/site/program/financial/exchangeJSON"
            f"?authkey={urllib.parse.quote(api_key)}"
            f"&searchdate={search_date}"
            "&data=AP01"
        )

        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
        )

        with urllib.request.urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        if isinstance(data, dict):
            if data.get("result") != 1:
                message = data.get("message") or data.get("result") or "API 오류"
                raise RuntimeError(f"서울외국환중개 API 오류: {message}")
            raise RuntimeError("환율 데이터를 찾을 수 없습니다.")

        if not isinstance(data, list):
            raise RuntimeError("응답 형식이 올바르지 않습니다.")

        for item in data:
            cur_unit = str(item.get("cur_unit", "")).strip()
            match = False

            if currency_code == "JPY":
                match = cur_unit in ("JPY", "JPY(100)")
            elif currency_code == "CNY":
                match = cur_unit in ("CNY", "CNH")
            else:
                match = cur_unit == currency_code

            if match:
                for field in ("deal_bas_r", "tts", "ttb", "bkpr", "kftc_deal_bas_r"):
                    value = item.get(field)
                    if value is not None and str(value).strip() != "":
                        return float(str(value).replace(",", "")), "서울외국환중개 월평균 환율"

                raise RuntimeError(f"{currency_code}에 대한 환율 정보가 없습니다.")

        raise RuntimeError(f"{currency_code} 정보를 찾을 수 없습니다.")

    rate = fetch_fallback_rate(currency_code)
    return rate, "공개 환율 API(데모용)"


st.set_page_config(page_title="실시간 환율 조회", layout="wide")

st.title("서울외국환중개 환율 조회")
st.caption("월평균 환율 기준 • 30초마다 자동 갱신")

api_key = get_api_key()
selected_currency = st.selectbox("통화 선택", list(CURRENCIES.keys()), index=0)

if api_key:
    st.sidebar.success("API Key가 입력되었습니다.")
else:
    st.sidebar.warning("API Key가 없어서 데모용 환율을 표시합니다.")

st.sidebar.write("사용 방법")
st.sidebar.write("1. 서울외국환중개 API 키를 입력하세요.")
st.sidebar.write("2. 통화를 선택하세요.")
st.sidebar.write("3. 페이지가 30초마다 자동으로 갱신됩니다.")

try:
    rate, source = fetch_exchange_rate(selected_currency, api_key)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    st.metric(
        label=f"{selected_currency} / KRW",
        value=f"{rate:,.2f} KRW",
        delta=f"최근 갱신: {now}",
    )

    st.write(f"- 기준 시각: {now}")
    st.write(f"- 통화명: {CURRENCIES[selected_currency]}")
    st.write(f"- 기준: {source}")

except Exception as e:
    st.error(f"환율 조회 실패: {e}")

st_autorefresh = st.empty()
st_autorefresh.markdown("<meta http-equiv=\"refresh\" content=\"30\">", unsafe_allow_html=True)
