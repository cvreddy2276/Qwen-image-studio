import { useEffect, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [image, setImage] = useState(null);
  const [enhancedPrompt, setEnhancedPrompt] = useState("");
  const [history, setHistory] = useState([]);
  const [error, setError] = useState("");

  async function loadHistory() {
    try {
      const response = await fetch(`${API_URL}/history`);

      if (!response.ok) {
        throw new Error("Could not load image history");
      }

      const data = await response.json();
      setHistory(data.images || []);
    } catch (err) {
      console.error(err);
    }
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function generateImage(event) {
    event.preventDefault();

    if (!prompt.trim() || loading) return;

    setLoading(true);
    setError("");
    setImage(null);
    setEnhancedPrompt("");

    try {
      const response = await fetch(`${API_URL}/generate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          prompt: prompt.trim(),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Image generation failed"
        );
      }

      setImage(`${API_URL}${data.image_url}`);
      setEnhancedPrompt(data.enhanced_prompt);

      await loadHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>✨ Qwen Image Studio</h1>
          <p>AI-powered image generation</p>
        </div>

        <span className="model-badge">
          Qwen 3.5 4B + Stable Diffusion
        </span>
      </header>

      <main className="container">
        <section className="generator-card">
          <h2>Create something amazing</h2>

          <p className="description">
            Describe your imagination and let AI bring it to life.
          </p>

          <form onSubmit={generateImage}>
            <label htmlFor="prompt">Your image description</label>

            <textarea
              id="prompt"
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              placeholder="A futuristic Japanese city at night..."
              rows={5}
              maxLength={2000}
              disabled={loading}
            />

            <button
              type="submit"
              className="generate-button"
              disabled={loading || !prompt.trim()}
            >
              {loading ? "Generating image..." : "✨ Generate Image"}
            </button>
          </form>

          {error && (
            <div className="error" role="alert">
              {error}
            </div>
          )}
        </section>

        <section className="result-card">
          <h2>Generated Image</h2>

          {loading ? (
            <div className="placeholder" role="status">
              <div className="spinner" />
              <p>Qwen and Stable Diffusion are creating your image...</p>
            </div>
          ) : image ? (
            <div className="result">
              <img src={image} alt={prompt} />

              <a
                href={image}
                download
                target="_blank"
                rel="noopener noreferrer"
                className="download-button"
              >
                ⬇ View / Download Image
              </a>
            </div>
          ) : (
            <div className="placeholder">
              <span className="placeholder-icon">🎨</span>
              <p>Your generated image will appear here.</p>
            </div>
          )}

          {enhancedPrompt && (
            <div className="enhanced-prompt">
              <h3>🧠 Qwen's Enhanced Prompt</h3>
              <p>{enhancedPrompt}</p>
            </div>
          )}
        </section>

        <section className="gallery-section">
          <div className="gallery-heading">
            <h2>🖼️ Image Gallery</h2>
            <button type="button" onClick={loadHistory}>
              Refresh
            </button>
          </div>

          {history.length === 0 ? (
            <p className="empty-gallery">
              No images yet. Generate your first image!
            </p>
          ) : (
            <div className="gallery">
              {history.map((item) => (
                <a
                  href={`${API_URL}${item.url}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  key={item.filename}
                  className="gallery-item"
                >
                  <img
                    src={`${API_URL}${item.url}`}
                    alt={`Generated image ${item.filename}`}
                    loading="lazy"
                  />
                  <p>{item.filename}</p>
                </a>
              ))}
            </div>
          )}
        </section>
      </main>

      <footer>
        Built with React, FastAPI, Ollama and ComfyUI
      </footer>
    </div>
  );
}

export default App;