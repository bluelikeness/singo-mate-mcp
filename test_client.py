"""MCP 서버 동작 확인용 테스트 클라이언트 (Streamable HTTP)."""
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    async with streamablehttp_client("http://127.0.0.1:8000/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("TOOLS:", [t.name for t in tools.tools])
            assert {t.name for t in tools.tools} == {
                "get_report_guide", "draft_report", "track_status"
            }, "도구 3개가 아닙니다"

            r1 = await session.call_tool(
                "get_report_guide", {"report_type": "illegal_parking"}
            )
            t1 = r1.content[0].text
            print("--- get_report_guide(illegal_parking) ---")
            print(t1)
            assert "불법 주정차" in t1 and "앱으로 현장에서 직접 찍은 사진" in t1

            r2 = await session.call_tool(
                "draft_report",
                {
                    "report_type": "pothole",
                    "location": "서울 강서구 화곡로 100 앞",
                    "time": "12월 5일 오후 3시",
                    "details": "지름 30cm 깊이 10cm",
                },
            )
            t2 = r2.content[0].text
            print("--- draft_report(pothole) ---")
            print(t2)
            assert "포트홀" in t2 and "화곡로 100" in t2 and "30cm" in t2

            r3 = await session.call_tool("track_status", {"receipt_number": ""})
            t3 = r3.content[0].text
            print("--- track_status(빈 접수번호) ---")
            print(t3)
            assert "접수번호" in t3

            r4 = await session.call_tool(
                "get_report_guide", {"report_type": "unknown_type"}
            )
            t4 = r4.content[0].text
            print("--- get_report_guide(잘못된 유형) ---")
            print(t4)
            assert "알 수 없는 유형" in t4

            print("ALL TESTS PASSED")


asyncio.run(main())
