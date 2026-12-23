export async function POST(request) {
  const form = await request.formData();

  const res = await fetch(`${process.env.PYTHON_API_URL}/generate`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    return Response.json({ error: "Generation failed" }, { status: res.status });
  }
  return Response.json(await res.json());
}
