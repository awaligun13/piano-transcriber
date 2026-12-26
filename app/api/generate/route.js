export async function POST(request) {
  const form = await request.formData();

  const res = await fetch(`${process.env.PYTHON_API_URL}/generate`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    const detail = await res.json().catch(() => ({}));
    return Response.json(
      { error: detail.detail ?? "Generation failed" },
      { status: res.status }
    );
  }
  return Response.json(await res.json());
}