"""ESM3 tools: deployment settings and public adapter implementations."""
from protein_workbench_public.module_api import Module

def module():
    from .adapters import tools
    return Module(
        'workbench.esm3',
        {'zh-CN': 'ESM3 工具', 'en': 'ESM3 tools'},
        tools=tools(),
        settings={
            'token': {'type': 'string', 'title': {'zh-CN': 'Biohub 凭据', 'en': 'Biohub credential'}, 'secret': True, 'env': 'ESM_API_KEY', 'shared': {'group': 'biohub', 'title': {'zh-CN': 'Biohub 服务', 'en': 'Biohub'}, 'override': False}},
            'service_url': {'type': 'string', 'title': {'zh-CN': '服务地址', 'en': 'Service URL'}, 'description': 'Biohub service URL', 'default': 'https://biohub.ai', 'env': 'BIOHUB_SERVICE_URL', 'shared': {'group': 'biohub', 'title': {'zh-CN': 'Biohub 服务', 'en': 'Biohub'}, 'override': False}},
            'model_path': {'type': 'string', 'title': {'zh-CN': '模型目录', 'en': 'Model directory'}, 'description': 'Existing esm3-sm-open-v1 snapshot directory', 'env': 'ESM3_MODEL_PATH'},
            'device': {'type': 'string', 'title': {'zh-CN': '计算设备', 'en': 'Device'}, 'description': 'cpu, cuda or mps', 'env': 'PROFORGE_DEVICE', 'shared': {'group': 'local_runtime', 'title': {'zh-CN': '本地运行环境（默认）', 'en': 'Local runtime defaults'}, 'override': True}},
            'python': {'type': 'string', 'title': {'zh-CN': 'Python 路径', 'en': 'Python path'}, 'description': 'Existing Python executable with pinned esm and torch', 'env': 'PROFORGE_PYTHON', 'shared': {'group': 'local_runtime', 'title': {'zh-CN': '本地运行环境（默认）', 'en': 'Local runtime defaults'}, 'override': True}},
        },
    )
