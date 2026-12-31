# Pixel Pier pilot archive

[Native Qwen images and metadata](qwen-image-3.5/) · [Native GPT Image 2 images and metadata](gpt-image-2/) · [Published file manifest](manifest.json) · [Exact pilot prompts](../protocols/pilot-v1.json)

The public images are exact saved provider outputs. Their round JSON files contain the SHA-256, previous input hash and dimensions, request settings, duration, available token counters, commercial estimate, raw automatic observations and a single visual review. The public comparison uses the verified original as the centre reference. The Gemini output and its comparison data remain local pending review of Google Cloud's benchmark disclosure conditions.

| Public series | Output size | Native QR | Visually reviewed information | Editing observations |
|---|---|---|---|---|
| Qwen-Image-3.5 | 768 × 1365 | Both readers recovered the exact URL in all three images | ₹199, 9 AM and SAVE20 preserved | The cup changed, but the saucer also changed in rounds 1 and 3. The bean appeared in round 2 and was removed in round 3. |
| GPT Image 2 | 720 × 1280 | Both readers recovered the exact URL in all three images | ₹199, 9 AM and SAVE20 preserved | Local edits appeared. Rounds 2 and 3 moved the layout and reduced the lower QR margin. The reference crop became unreadable and fixed-position OCR misread shifted fields. |

The pilot tested delivery, preservation and measurement on one poster and three edits. Changes to the QR quiet zone could affect downstream readability even when the native QR still decodes.

## Storage plan

Store the six publishable pilot PNGs directly in Git, approximately 6.87 MB combined. The observed native pilot image sizes project to approximately 453 MB for 375 full-run images. At the same size, each model would need roughly 139–166 MB. Keep future approved full native archives as ZIPs per model in GitHub Releases. Provide per-image SHA-256 and predecessor manifests inside each ZIP and link the resulting assets from the experiment index. Keep lightweight per-round previews for browsing in Git. Regenerate full heatmaps and presentation derivatives from archived images. Keep full native local copies regardless of what is published. [GitHub repository limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) · [GitHub Release assets](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

The WaveSpeed terms include customer outputs in customer data and require applicable model-specific terms. Alibaba Model Studio states it does not claim ownership of outputs, subject to its rules and any underlying third-party rights. The public Qwen images are attributed, labeled as generated and published as research examples. The OpenAI API agreement assigns its rights in outputs to the customer where permitted. Google Cloud’s General Service Terms include replicability and reciprocal benchmarking conditions for public disclosure. The pilot archive does not convey a broader license to provider models or services. [WaveSpeed terms](https://wavespeed.ai/static/terms) · [WaveSpeed model-specific policy](https://wavespeed.ai/docs/commercial-use-policy) · [Alibaba terms](https://www.alibabacloud.com/help/en/legal/latest/alibaba-cloud-international-website-product-terms-of-service-v-3-8-0) · [OpenAI Services Agreement](https://openai.com/policies/services-agreement/) · [Google Cloud service terms](https://cloud.google.com/terms/service-terms)
