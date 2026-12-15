from __future__ import annotations
import copy
from pathlib import Path
from .util import read_json

class ConfigError(RuntimeError): pass

def merge(a,b):
    out=copy.deepcopy(a)
    for k,v in b.items():out[k]=merge(out[k],v) if isinstance(v,dict) and isinstance(out.get(k),dict) else copy.deepcopy(v)
    return out

def load_config(tool_root:Path,target_override=None):
    cfg=read_json(tool_root/'levelupdiag.config.json')
    local=tool_root/'levelupdiag.config.local.json'
    if local.is_file():cfg=merge(cfg,read_json(local))
    if cfg.get('schema')!='levelupdiag.config.v2':raise ConfigError('Unsupported config schema.')
    value=target_override or cfg.get('target_repo_root')
    if not value:raise ConfigError('Specify the KeyFlow repository with --target.')
    target=Path(value).expanduser()
    if not target.is_absolute():target=(Path.cwd() if target_override else tool_root)/target
    target=target.resolve();tool=tool_root.resolve()
    if not target.is_dir():raise ConfigError(f'Target directory not found: {target}')
    if target==tool or target.is_relative_to(tool) or tool.is_relative_to(target):raise ConfigError('KeyFlow and diagnostics must be separate, non-nested directories.')
    control=Path(cfg.get('control_dir','.levelupdiag'))
    if control.is_absolute():raise ConfigError('Relative control_dir required.')
    control=(tool/control).resolve()
    if control==tool or not control.is_relative_to(tool):raise ConfigError('Control directory must remain inside diagnostic application.')
    cfg.update(_tool_root=str(tool),_target_root=str(target),_control_root=str(control))
    # Deliberately no .env reading, DB reset, restore or remote providers.
    cfg['execution']['allow_target_mutation']=False
    cfg['execution']['allow_network']=False
    cfg['execution']['restore_generated_tracked_files']=[]
    return cfg
