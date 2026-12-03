# Image adapters / 图像适配器

v0.1 ships **only a disabled backend**. It returns `status: not_connected`, `image_paths: []`. No generated actor images exist in the demo. The UI status button checks this disabled adapter; it does not submit an image job.

`rilium_cast/adapters.py` defines `ImageRequest`, `ImageAdapter` and a registry. A replacement implements:

```python
class MyLocalAdapter:
    def generate(self, request: ImageRequest) -> dict:
        # Call your local model here; verify actual files before returning.
        return {
            'status': 'generated',
            'backend': 'your-backend-and-version',
            'image_paths': ['/absolute/path/to/verified-output.png'],
            'provenance': {'model': 'exact model', 'seed': request.seed}
        }
```

This is a contract example, not a working implementation. A future ComfyUI or other local adapter should read its endpoint explicitly from local configuration, submit a workflow compatible with the installed model, poll with a bounded timeout, validate output files, and record workflow/model version, seed and reference inputs. Never return `generated` when a job was merely queued or failed. Report timeout, connection refusal and missing model as explicit errors. Do not automatically fall back to a paid cloud service.

Register the class in `ADAPTERS`, call `get_adapter('your-name')` from an explicitly chosen command or backend route, and add tests against a stub plus the user's actual local backend. The UI currently has no backend selector, image renderer or reference-image upload. These need implementation before calling it an integrated visual workflow.

图像后端连通后仍需人工审查脸部锚点、左右侧特征、服装和跨镜头连续性。固定 seed 与提示词不能保证同一身份。后续可扩展模型参考图、适用的身份条件或局部编辑，但应依据实际模型能力验证，不能用“已锁定”文字替代视觉检验。
