"""ProteinMPNN tools: deployment settings and public adapter implementations."""
from protein_workbench_public.module_api import Module

def module():
    from .adapters import tools
    return Module(
        'workbench.proteinmpnn',
        {'zh-CN': 'ProteinMPNN 工具', 'en': 'ProteinMPNN tools'},
        tools=tools(),
        settings={
            'weights': {'type': 'string', 'title': {'zh-CN': '权重目录', 'en': 'Weights directory'}, 'description': 'Existing weights root', 'env': 'PROTEINMPNN_WEIGHTS'},
            'device': {'type': 'string', 'title': {'zh-CN': '计算设备', 'en': 'Device'}, 'description': 'cpu, cuda or mps', 'env': 'PROFORGE_DEVICE', 'shared': {'group': 'local_runtime', 'title': {'zh-CN': '本地运行环境（默认）', 'en': 'Local runtime defaults'}, 'override': True}},
        },
    )
