<div align="center">

<img src="assets/header-dark.svg" width="100%" alt="Descellia Ng. Computer Science Student · AI &amp; Machine Learning Enthusiast. Exploring intelligence through code, data, and research." />

<br />

<img src="assets/typing-dark.svg" width="620" alt="Learning how machines learn. Researching graph neural networks. Evaluating large language models. Building reliable AI systems." />

<br /><br />

<a href="https://www.linkedin.com/in/descellia12"><img src="assets/icons/linkedin.svg" height="40" alt="LinkedIn" /></a>&nbsp;
<a href="mailto:descelliiaa@gmail.com"><img src="assets/icons/email.svg" height="40" alt="Email descelliiaa@gmail.com" /></a>&nbsp;
<a href="https://github.com/descellia"><img src="assets/icons/github.svg" height="40" alt="GitHub" /></a>&nbsp;
<a href="https://instagram.com/descellia"><img src="assets/icons/instagram.svg" height="40" alt="Instagram" /></a>

</div>

<br />

## About Me

<table>
  <tr>
    <td width="58%" valign="middle">
      <p align="justify">Hi, I'm Descellia, a Computer Science student at <b>Universitas Multimedia Nusantara</b> with a strong interest in artificial intelligence, machine learning, and data-driven innovation.</p>
      <p align="justify">I enjoy exploring how technology can turn complex problems into meaningful solutions, from building intelligent systems and evaluating AI models to developing data-driven applications. My interests span AI research, intelligent systems, data analytics, and creating technology-driven solutions with real-world impact.</p>
      <p align="justify">Always curious, always learning, and open to opportunities to collaborate, create, and grow.</p>
    </td>
    <td width="42%" valign="middle" align="center">
      <img src="assets/developer-dark.svg" width="100%" alt="Illustration of Descellia typing on a laptop at a minimalist desk with coffee, a notebook, and flowers." />
    </td>
  </tr>
</table>

<details>
<summary><b>Developer profile, as code</b></summary>
<br />

```python
class DescelliaNg:
    """Computer Science student exploring how to make AI reliable and useful."""

    location = "Indonesia"
    education = "Computer Science @ Universitas Multimedia Nusantara"
    experience = (
        "LLM & Data Evaluation Intern @ AI Rudder",
        "MDM Data Analyst Intern @ Kawan Lama Group",
    )
    research = "GATv2 for IGD risk classification on population graphs"
    focus = ("LLM evaluation", "graph neural networks", "AI reliability")

    def mindset(self) -> str:
        return "Stay curious. Measure carefully. Build with purpose."


me = DescelliaNg()
print(me.mindset())
```

</details>

<p align="center"><img src="assets/divider.svg" width="100%" alt="" /></p>

## Technical Toolkit

<img src="assets/toolkit-dark.svg" width="100%" alt="Languages: Python, R, Java, Kotlin, PHP, JavaScript, SQL. AI and machine learning: PyTorch Geometric, scikit-learn, Hugging Face, FAISS, NLTK. Data and visualization: pandas, NumPy, Jupyter, Plotly, Power BI, Tableau, Looker Studio. Web development: Laravel, Livewire, Tailwind CSS, HTML5, CSS, MySQL. Tools: Git, GitHub, VS Code, Figma, LaTeX, n8n, Android Studio." />

<details>
<summary>Plain-text list</summary>
<br />

| Area | Tools |
|---|---|
| Languages | Python, R, Java, Kotlin, PHP, JavaScript, SQL |
| AI & machine learning | PyTorch Geometric, scikit-learn, Hugging Face (Sentence Transformers), FAISS, NLTK |
| Data & visualization | pandas, NumPy, Jupyter, Plotly, Power BI, Tableau, Looker Studio |
| Web development | Laravel, Livewire, Tailwind CSS, HTML5, CSS, MySQL |
| Tools | Git, GitHub, VS Code, Figma, LaTeX, n8n, Android Studio |

</details>

## Featured Projects

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/projects/gatv2-dark.svg" width="100%" alt="Abstract graph with attention edges" />
      <h3>IGD Risk Classification with GATv2</h3>
      <sub>Undergraduate thesis · in progress · not public yet</sub>
      <p>Classifies questionnaire-defined Internet Gaming Disorder risk on a population graph built from respondents' demographic and gaming-activity similarity, using gaming disorder and self-reported neuropsychological indicators as node features. GATv2 is compared with GCN and tabular baselines under the same evaluation protocol.</p>
      <p><code>Python</code> <code>PyTorch Geometric</code> <code>scikit-learn</code></p>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/descellia/llm-as-a-judge-dialogue-qc">
        <img src="assets/projects/llm-judge-dark.svg" width="100%" alt="Chat bubbles next to a rubric card" />
      </a>
      <h3><a href="https://github.com/descellia/llm-as-a-judge-dialogue-qc">LLM-as-a-Judge Dialogue QC</a></h3>
      <sub>Internship project · public repository</sub>
      <p>Manual QC of annotated multi-turn dialogues is slow and hard to keep consistent. This pipeline codifies the QC guideline into a 0 to 100 rubric, flags issues turn by turn with severity and confidence, and writes an Excel report for human review. Its labels matched reviewers on 50 of 57 dialogues in an early validation.</p>
      <p><code>Python</code> <code>OpenAI API</code> <code>pandas</code></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/descellia/vendor-data-enrichment-rag">
        <img src="assets/projects/rag-dark.svg" width="100%" alt="Documents flowing into retrieval and a ranked list" />
      </a>
      <h3><a href="https://github.com/descellia/vendor-data-enrichment-rag">Vendor Data Enrichment RAG</a></h3>
      <sub>Internship project · public repository</sub>
      <p>Before an ERP migration, vendor records needed business descriptions and standard industry codes. The pipeline searches the web, writes a clean description with an LLM, retrieves candidate KBLI codes with TF-IDF, SBERT, BM25, and a knowledge graph, then lets the LLM re-rank them with a confidence label.</p>
      <p><code>Python</code> <code>SBERT</code> <code>FAISS</code> <code>Claude API</code></p>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/descellia/dreamore-mobile-app-design">
        <img src="assets/projects/dreamore-dark.svg" width="100%" alt="Phone with a crescent moon and stars" />
      </a>
      <h3><a href="https://github.com/descellia/dreamore-mobile-app-design">Dreamore</a></h3>
      <sub>HCI project · UI/UX case study</sub>
      <p>A mobile app concept for recording dreams and understanding sleep. The work moves from personas, storyboards, and scenarios to a design system and high-fidelity screens for dream playback, sleep scores, and brainwave-based analysis.</p>
      <p><code>Figma</code> <code>UI/UX</code> <code>Design system</code></p>
    </td>
  </tr>
</table>

<p align="center">More projects: <a href="https://github.com/descellia/Koffnes-Cafe">Koffnes Cafe</a> (Laravel ordering and cashier system) · <a href="https://github.com/descellia/Tixplore">Todora</a> (team-built PHP task manager) · <a href="https://github.com/descellia/Seat-Management">Seat Management</a> (front-end seating prototype)</p>

<p align="center"><img src="assets/divider.svg" width="100%" alt="" /></p>

## Research & Interests

<table>
  <tr>
    <td width="50%" valign="top"><b>✦ Artificial Intelligence</b><br />Machine learning, deep learning, generative AI, and intelligent application development.</td>
    <td width="50%" valign="top"><b>✦ Graph Neural Networks</b><br />Graph attention networks, population graphs, graph-based classification, and representation learning.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><b>✦ Large Language Models</b><br />Conversational AI, prompt engineering, LLM evaluation, and LLM-as-a-Judge.</td>
    <td width="50%" valign="top"><b>✦ AI Reliability</b><br />Quality control, error analysis, root cause analysis, model consistency, and response evaluation.</td>
  </tr>
</table>

<img src="assets/neural-network-dark.svg" width="100%" alt="Decorative animated network of nodes. It illustrates research interests and is not a diagram of a specific model." />

## My Journey

<img src="assets/journey-dark.svg" width="700" alt="Computer Science at Universitas Multimedia Nusantara, expected to graduate in 2027. Web development projects: Koffnes Cafe, Todora, and Seat Management. MDM Data Analyst Intern at Kawan Lama Group: vendor data enrichment and KBLI classification with RAG. LLM and Data Evaluation Intern at AI Rudder: conversation QC, root cause analysis, and LLM-as-a-Judge. Undergraduate thesis on GATv2 for IGD risk classification, in progress." />

<p align="center"><img src="assets/divider.svg" width="100%" alt="" /></p>

## GitHub Analytics

<img src="https://raw.githubusercontent.com/descellia/descellia/output/analytics-dark.svg" width="100%" alt="GitHub analytics: contributions, commits, pull requests and issues, public repositories, stars, contribution streak, and language mix by bytes in public repositories. Updated daily by GitHub Actions." />

<sub>Generated daily from the GitHub API by <a href="https://github.com/descellia/descellia/blob/main/.github/workflows/profile-assets.yml">a GitHub Action</a>. The language mix shows code bytes in public repositories, not skill level.</sub>

### Contribution Activity

<img src="https://raw.githubusercontent.com/descellia/descellia/output/github-contribution-grid-snake-dark.svg" width="100%" alt="Animated snake moving across the contribution graph of the last year." />

<details>
<summary><b>❀ Contribution garden</b></summary>
<br />

<img src="https://raw.githubusercontent.com/descellia/descellia/output/garden-dark.svg" width="100%" alt="Contribution garden: one plant per week of the last year. Taller plants mean more contributions; flower color follows GitHub's contribution level." />

Each plant is one week of the last year. Its height grows with that week's contributions, and the flower color follows GitHub's own contribution level. A small dot marks a quiet week.

</details>

## Currently Exploring

<p>✧ Advanced graph neural networks &nbsp; ✧ Model interpretability &nbsp; ✧ LLM evaluation &nbsp; ✧ AI agents &nbsp; ✧ Generative AI &nbsp; ✧ Reliable AI systems</p>

<sub>Things I'm learning and experimenting with, not areas of established expertise.</sub>

## Let's Connect

I'm always open to thoughtful conversations, research collaborations, and opportunities to build meaningful things with technology. The quickest way to reach me is by [email](mailto:descelliiaa@gmail.com) or on [LinkedIn](https://www.linkedin.com/in/descellia12).

<br />

<img src="assets/footer-dark.svg" width="100%" alt="Thank you for stopping by. Descellia Ng." />
