from rest_framework import viewsets, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Job, Source
from .serializers import JobSerializer, SourceSerializer
from django.conf import settings
import os, json

# List jobs
class JobViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Job.objects.all().order_by('-created_at')
    serializer_class = JobSerializer

class SourceViewSet(viewsets.ModelViewSet):
    queryset = Source.objects.all()
    serializer_class = SourceSerializer

# AI filter endpoint
@api_view(['POST'])
def filter_jobs(request):
    """
    POST body:
    {
      "skills": ["python","django","react"],
      "max_results": 10
    }
    """
    data = request.data
    skills = data.get('skills', [])
    max_results = int(data.get('max_results', 10))

    # get recent jobs
    jobs = Job.objects.all().order_by('-created_at')[:200]
    jobs_data = JobSerializer(jobs, many=True).data

    # Try AI filter with OpenAI if key present
    OPENAI_KEY = os.environ.get('OPENAI_API_KEY')
    if OPENAI_KEY:
        try:
            import openai
            openai.api_key = OPENAI_KEY
            # build prompt: give jobs and ask to score top N by fit to skills
            prompt = build_prompt(skills, jobs_data, max_results)
            resp = openai.ChatCompletion.create(
                model="gpt-4o-mini", # change as available
                messages=[{"role":"user","content": prompt}],
                temperature=0.2,
                max_tokens=1500
            )
            text = resp.choices[0].message.content
            # Expect JSON array of job URLs or indices. Try parse
            try:
                parsed = json.loads(text)
            except Exception:
                # fallback: try to extract lines (simple)
                parsed = simple_parse(text)
            # Build filtered list
            filtered = []
            # If parsed is list of urls or titles or indices
            for item in parsed:
                # try by url
                job = None
                if isinstance(item, str) and item.startswith("http"):
                    job = next((j for j in jobs if j.url == item), None)
                elif isinstance(item, int):
                    if 0 <= item < len(jobs):
                        job = jobs[item]
                else:
                    # match by title substring
                    job = next((j for j in jobs if item.lower() in (j.title or "").lower()), None)
                if job:
                    filtered.append(job)
                if len(filtered) >= max_results:
                    break
            # serialize
            return Response(JobSerializer(filtered, many=True).data)
        except Exception as e:
            print("AI error:", e)
            # fallback to rule-based filter below

    # Fallback: simple keyword scoring
    skills_lc = [s.lower() for s in skills]
    scored = []
    for j in jobs:
        text_fields = " ".join([j.title or "", j.description or "", j.company or ""]).lower()
        score = sum(text_fields.count(s) for s in skills_lc)
        scored.append((score, j))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [j for score, j in scored if score > 0][:max_results]
    # if none matched, return top recent
    if not top:
        top = list(jobs[:max_results])
    return Response(JobSerializer(top, many=True).data)


def build_prompt(skills, jobs_data, max_results=10):
    # Build concise JSON prompt asking model to return JSON list of job urls that best match skills
    brief_jobs = []
    for idx, j in enumerate(jobs_data):
        brief_jobs.append({
            "index": idx,
            "title": j.get("title"),
            "company": j.get("company"),
            "location": j.get("location"),
            "url": j.get("url"),
            "description": (j.get("description") or "")[:800]  # clip
        })
    prompt = (
        "You are an assistant that ranks job postings by relevance to a candidate's skills.\n"
        f"Candidate skills: {skills}\n"
        "Here is a JSON array of jobs (index, title, company, url, description). Return a JSON array containing the top "
        f"{max_results} indices (integers) of the most relevant jobs in descending order of fit. "
        "Only return a JSON array of integers, no commentary.\n"
        f"Jobs: {json.dumps(brief_jobs)}"
    )
    return prompt

def simple_parse(text):
    # crude: extract integers from text
    import re
    nums = re.findall(r'\d+', text)
    return [int(n) for n in nums]
