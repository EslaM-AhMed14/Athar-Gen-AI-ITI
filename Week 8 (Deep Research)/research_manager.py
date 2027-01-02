from agents import Runner, trace, gen_trace_id, custom_span
from search_agent import search_agent, SearchResult
from planner_agent import planner_agent, WebSearchItem, WebSearchPlan
from writer_agent import writer_agent, ReportData
from emailer import send_email
from i18n import detect_language, t
import asyncio
import json


class ResearchManager:

    async def run(self, query: str):
        """ Run the deep research process, yielding (status, report) updates """
        lang = detect_language(query)
        status = []
        trace_id = gen_trace_id()
        with trace("Research trace", trace_id=trace_id):
            status.append(t(lang, "start", url=f"https://platform.openai.com/traces/trace?trace_id={trace_id}"))
            yield "\n\n".join(status), ""

            search_plan = await self.plan_searches(query)
            status.append(t(lang, "planned", n=len(search_plan.searches)) + "\n"
                          + "\n".join(f"{i}. `{s.query}`" for i, s in enumerate(search_plan.searches, 1)))
            yield "\n\n".join(status), ""

            search_results = await self.perform_searches(search_plan)
            for i, r in enumerate(search_results, 1):
                if isinstance(r, SearchResult):
                    status.append(t(lang, "search_ok", i=i, n=len(r.sources)))
                else:
                    status.append(t(lang, "search_failed", i=i, error=r))
            evidence = self.combine_evidence(search_plan, search_results)
            if not evidence["findings"]:
                status.append(t(lang, "all_failed"))
                yield "\n\n".join(status), ""
                return
            status.append(t(lang, "writing", n=len(evidence["sources"])))
            yield "\n\n".join(status), ""

            report = await self.write_report(query, lang, evidence)
            status.append(t(lang, "sending"))
            yield "\n\n".join(status), report.markdown_report

            delivery = await self.send_email(report)
            status.append(t(lang, delivery["status"], **delivery))
            yield "\n\n".join(status), report.markdown_report

    async def plan_searches(self, query: str) -> WebSearchPlan:
        """ Plan the searches to perform for the query """
        result = await Runner.run(planner_agent, f"Query: {query}")
        return result.final_output

    async def perform_searches(self, search_plan: WebSearchPlan) -> list:
        """ Run all searches at the same time; a failed search comes back as its exception """
        tasks = [self.search(item) for item in search_plan.searches]
        return await asyncio.gather(*tasks, return_exceptions=True)

    async def search(self, item: WebSearchItem) -> SearchResult:
        """ Perform a search for the query """
        input_message = f"Search term: {item.query}\nReason for searching: {item.reason}"
        result = await Runner.run(search_agent, input_message)
        return result.final_output

    def combine_evidence(self, search_plan: WebSearchPlan, search_results: list) -> dict:
        """ Keep the successful results, remove duplicate sources, and note the failed searches """
        with custom_span("combine_evidence") as span:
            sources, findings, failed = {}, [], []
            for item, r in zip(search_plan.searches, search_results):
                if not isinstance(r, SearchResult):
                    failed.append({"query": item.query, "error": str(r)})
                    continue
                ids = []
                for s in r.sources:
                    key = s.url.rstrip("/").lower()
                    if key not in sources:
                        sources[key] = {"id": f"S{len(sources) + 1}", "title": s.title, "url": s.url}
                    ids.append(sources[key]["id"])
                findings.append({"query": item.query, "summary": r.summary, "sources": ids})
            evidence = {"findings": findings, "sources": list(sources.values()), "failed_searches": failed}
            span.span_data.data.update({"unique_sources": len(sources), "failed_searches": failed})
        return evidence

    async def write_report(self, query: str, lang: str, evidence: dict) -> ReportData:
        """ Write the report for the query """
        language = "Arabic" if lang == "ar" else "the same language as the query"
        input_message = (f"Original query: {query}\nReport language: {language}\n"
                         f"Evidence: {json.dumps(evidence, ensure_ascii=False)}")
        result = await Runner.run(writer_agent, input_message)
        return result.final_output

    async def send_email(self, report: ReportData) -> dict:
        """ Send (or simulate) the email and record the real status in the trace """
        with custom_span("send_email") as span:
            delivery = await asyncio.to_thread(send_email, report.title, report.markdown_report)
            span.span_data.data.update(delivery)
        return delivery
