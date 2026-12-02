"""ProteinMPNN tools: deployment settings and public adapter implementations."""
from protein_workbench_public.module_api import Module

def module():
    from .adapters import tools
    return Module(
        'workbench.proteinmpnn',
        {'zh-CN': 'ProteinMPNN 工具', 'en': 'ProteinMPNN tools'},
        tools=tools(),
        settings={
            'source': {'type': 'string', 'title': {'zh-CN': '源码目录', 'en': 'Source directory'}, 'description': 'Existing ProteinMPNN source directory', 'env': 'PROTEINMPNN_SOURCE'},
            'weights': {'type': 'string', 'title': {'zh-CN': '权重目录', 'en': 'Weights directory'}, 'description': 'Existing weights root', 'env': 'PROTEINMPNN_WEIGHTS'},
            'python': {'type': 'string', 'title': {'zh-CN': 'Python 路径', 'en': 'Python path'}, 'description': 'Existing Python executable with torch, numpy and gemmi', 'env': 'PROFORGE_PYTHON', 'shared': {'group': 'local_runtime', 'title': {'zh-CN': '本地运行环境（默认）', 'en': 'Local runtime defaults'}, 'override': True}},
            'device': {'type': 'string', 'title': {'zh-CN': '计算设备', 'en': 'Device'}, 'description': 'cpu, cuda or mps', 'env': 'PROFORGE_DEVICE', 'shared': {'group': 'local_runtime', 'title': {'zh-CN': '本地运行环境（默认）', 'en': 'Local runtime defaults'}, 'override': True}},
        },
    )
