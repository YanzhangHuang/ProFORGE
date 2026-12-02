import { i18n, text } from './i18n'
const messages = {
  "enabled": { "zh-CN": "已启用", "en": "Enabled" },
  "disabled": { "zh-CN": "已停用", "en": "Disabled" },
  "deployment_settings": { "zh-CN": "部署设置", "en": "Deployment settings" },
  "shared_settings": { "zh-CN": "共享服务与环境设置", "en": "Shared settings" },
  "used_by": { "zh-CN": "用于：{0}", "en": "Used by: {0}" },
  "uses_shared_group": { "zh-CN": "共享设置：{0}（在上方统一配置）", "en": "Shared settings: {0} (configured above)" },
  "no_configuration_needed": { "zh-CN": "无需配置", "en": "No configuration needed" },
  "save_settings": { "zh-CN": "保存设置", "en": "Save settings" },
  "clear_secret": { "zh-CN": "清除已存凭据", "en": "Clear saved credential" },
  "secret_saved_placeholder": { "zh-CN": "已保存（留空保持不变，输入新值可更新）", "en": "Saved (leave blank to keep, enter new value to update)" },
  "override_placeholder": { "zh-CN": "留空则继承共享默认", "en": "Leave blank to inherit shared default" },
  "status_app": { "zh-CN": "已保存（应用内）", "en": "Saved in app" },
  "status_shared_app": { "zh-CN": "继承共享设置", "en": "Inherited from shared settings" },
  "status_env": { "zh-CN": "来自环境变量 {0}", "en": "From env {0}" },
  "status_default": { "zh-CN": "默认：{0}", "en": "Default: {0}" },
  "status_unset": { "zh-CN": "未配置", "en": "Not configured" },
  "disable": { "zh-CN": "停用", "en": "Disable" },
  "enable": { "zh-CN": "启用", "en": "Enable" },
  "uninstall": { "zh-CN": "卸载", "en": "Uninstall" },
  "module_file_whl": { "zh-CN": "模块文件 (.whl)", "en": "Module file (.whl)" },
  "entry_point": { "zh-CN": "入口", "en": "Entry point" },
  "installing": { "zh-CN": "安装中…", "en": "Installing…" },
  "install_file": { "zh-CN": "安装文件", "en": "Install file" },
  "load_installed_module": { "zh-CN": "载入已安装模块", "en": "Load installed module" },
  "no_modules_installed": { "zh-CN": "尚未安装模块", "en": "No modules installed" }
};
const t = i18n.translator(messages)
import { useRef, useState } from 'react'
import { client, type ModuleRecord, type SettingStatus, type SharedSettingsGroup } from './host-client'

type Props = { disabled: boolean; refresh(): Promise<void>; invalidateRefresh(): void; fail(error: unknown): void }
type Perform = (action: () => Promise<unknown>) => Promise<void>

function statusHint(status?: SettingStatus): string {
  if (!status) return ''
  if (status.source === 'app') return t("status_app")
  if (status.source === 'shared_app') return t("status_shared_app")
  if (status.source === 'env' && status.env) return t("status_env", { "0": status.env })
  if (status.source === 'default' && status.default) return t("status_default", { "0": status.default })
  return t("status_unset")
}

function SharedGroupSettings({ group, perform }: { group: SharedSettingsGroup; perform: Perform }) {
  const [values, setValues] = useState<Record<string, unknown>>(group.values)
  const [secrets, setSecrets] = useState<Record<string, string>>({})
  const entries = Object.entries(group.schema)

  function buildPayload(): Record<string, unknown> {
    const payload: Record<string, unknown> = {}
    for (const [name, declaration] of entries) {
      const field = declaration && typeof declaration === 'object' ? declaration as Record<string, unknown> : {}
      if (field.secret) {
        const next = secrets[name] ?? ''
        if (next.trim()) payload[name] = next
      } else {
        payload[name] = String(values[name] ?? '')
      }
    }
    return payload
  }

  return <details open>
    <summary>{group.title}</summary>
    <fieldset>
      <legend>{t("used_by", { "0": group.modules.map(item => item.name).join(' · ') })}</legend>
      {entries.map(([name, declaration]) => {
        const field = declaration && typeof declaration === 'object' ? declaration as Record<string, unknown> : {}
        const status = group.status[name]
        const secret = Boolean(field.secret)
        const hint = statusHint(status)
        const placeholder = secret
          ? (status?.saved ? t("secret_saved_placeholder") : (status?.env ? t("status_env", { "0": status.env }) : ''))
          : (typeof field.default === 'string' ? field.default : (status?.env ? `${status.env}` : ''))
        return <div key={name}>
          <label>
            {text((field.title ?? name) as import('@protein-workbench/module-ui').DisplayText)}
            {hint && <small style={{ marginLeft: 6, opacity: 0.75 }}>{hint}</small>}
            <input
              aria-label={`${group.title}: ${name}`}
              type={secret ? 'password' : 'text'}
              autoComplete="off"
              placeholder={placeholder}
              value={secret ? (secrets[name] ?? '') : String(values[name] ?? '')}
              onChange={event => {
                const next = event.target.value
                if (secret) setSecrets(current => ({ ...current, [name]: next }))
                else setValues(current => ({ ...current, [name]: next }))
              }}
            />
          </label>
          {secret && status?.saved && <button type="button" onClick={() => void perform(async () => { await client.configureShared(group.id, { [name]: null }); setSecrets(current => ({ ...current, [name]: '' })) })}>{t("clear_secret")}</button>}
        </div>
      })}
      <button onClick={() => void perform(async () => { await client.configureShared(group.id, buildPayload()); setSecrets({}) })}>{t("save_settings")}</button>
    </fieldset>
  </details>
}

function ModuleSettings({ module, sharedGroups, perform }: { module: ModuleRecord; sharedGroups: SharedSettingsGroup[]; perform: Perform }) {
  const [settings, setSettings] = useState<Record<string, unknown>>(module.settings)
  const [secrets, setSecrets] = useState<Record<string, string>>({})
  const schemaEntries = Object.entries(module.settings_schema)

  const pureSharedGroups: string[] = []
  const visibleEntries = schemaEntries.filter(([, declaration]) => {
    const field = declaration && typeof declaration === 'object' ? declaration as Record<string, unknown> : {}
    const shared = field.shared
    if (shared && typeof shared === 'object' && !(shared as Record<string, unknown>).override) {
      const groupId = String((shared as Record<string, unknown>).group ?? '')
      if (groupId && !pureSharedGroups.includes(groupId)) pureSharedGroups.push(groupId)
      return false
    }
    if (typeof shared === 'string') {
      if (!pureSharedGroups.includes(shared)) pureSharedGroups.push(shared)
      return false
    }
    return true
  })

  const sharedGroupLabels = pureSharedGroups.map(id => sharedGroups.find(item => item.id === id)?.title ?? id)

  function buildPayload(): Record<string, unknown> {
    const payload: Record<string, unknown> = {}
    for (const [name, declaration] of visibleEntries) {
      const field = declaration && typeof declaration === 'object' ? declaration as Record<string, unknown> : {}
      if (field.secret) {
        const next = secrets[name] ?? ''
        if (next.trim()) payload[name] = next
      } else {
        payload[name] = String(settings[name] ?? '')
      }
    }
    return payload
  }

  return <details><summary>{module.name} · {module.enabled ? t("enabled") : t("disabled")}</summary>
    {module.load_error && <p role="alert">{module.load_error}</p>}
    <fieldset><legend>{t("deployment_settings")}</legend>
      {sharedGroupLabels.length > 0 && <p><small>{t("uses_shared_group", { "0": sharedGroupLabels.join(' · ') })}</small></p>}
      {visibleEntries.map(([name, declaration]) => {
        const field = declaration && typeof declaration === 'object' ? declaration as Record<string, unknown> : {}
        const status = module.settings_status?.[name]
        const secret = Boolean(field.secret)
        const isOverride = Boolean(status?.override)
        const hint = statusHint(status)
        const placeholder = secret
          ? (status?.saved ? t("secret_saved_placeholder") : (status?.env ? t("status_env", { "0": status.env }) : ''))
          : (isOverride ? t("override_placeholder") : (typeof field.default === 'string' ? field.default : (status?.env ? `${status.env}` : '')))
        return <div key={name}>
          <label>
            {text((field.title ?? name) as import('@protein-workbench/module-ui').DisplayText)}
            {hint && <small style={{ marginLeft: 6, opacity: 0.75 }}>{hint}</small>}
            <input
              aria-label={`${module.name}: ${name}`}
              type={secret ? 'password' : 'text'}
              autoComplete="off"
              placeholder={placeholder}
              value={secret ? (secrets[name] ?? '') : String(settings[name] ?? '')}
              onChange={event => {
                const next = event.target.value
                if (secret) setSecrets(current => ({ ...current, [name]: next }))
                else setSettings(current => ({ ...current, [name]: next }))
              }}
            />
          </label>
          {secret && status?.saved && <button type="button" onClick={() => void perform(async () => { await client.configure(module.id, { [name]: null }); setSecrets(current => ({ ...current, [name]: '' })) })}>{t("clear_secret")}</button>}
        </div>
      })}
      {!visibleEntries.length && !sharedGroupLabels.length && <p>{t("no_configuration_needed")}</p>}
      {visibleEntries.length > 0 && <button onClick={() => void perform(async () => { await client.configure(module.id, buildPayload()); setSecrets({}) })}>{t("save_settings")}</button>}
      <button onClick={() => void perform(() => client.enable(module.id, !module.enabled))}>{module.enabled ? t("disable") : t("enable")}</button>
      <button onClick={() => void perform(() => client.uninstall(module.id))}>{t("uninstall")}</button>
    </fieldset>
  </details>
}

export function ModuleManagement({ modules, sharedSettings = [], disabled, refresh, invalidateRefresh, fail }: Props & { modules: ModuleRecord[]; sharedSettings?: SharedSettingsGroup[] }) {
  const [entry, setEntry] = useState('workbench_notes:module')
  const [file, setFile] = useState<File | null>(null)
  const [pending, setPending] = useState(false)
  const pendingNow = useRef(false)
  async function perform(action: () => Promise<unknown>) {
    if (disabled || pendingNow.current) return
    pendingNow.current = true; setPending(true); invalidateRefresh()
    try { await action(); await refresh() } catch (error) { fail(error) } finally { pendingNow.current = false; setPending(false) }
  }
  return <><fieldset disabled={disabled || pending}>
    {sharedSettings.length > 0 && <section aria-label={t("shared_settings")}>
      <h3>{t("shared_settings")}</h3>
      {sharedSettings.map(group => <SharedGroupSettings key={group.id + JSON.stringify(group.values) + JSON.stringify(group.status)} group={group} perform={perform} />)}
    </section>}
    <label>{t("module_file_whl")}<input type="file" accept=".whl" disabled={disabled || pending} onChange={event => setFile(event.target.files?.[0] ?? null)} /></label>
    <label>{t("entry_point")}<input value={entry} disabled={disabled || pending} onChange={event => setEntry(event.target.value)} /></label>
    <button disabled={disabled || pending || !file} onClick={() => { if (file) void perform(() => client.installPackage(file, entry)) }}>{pending ? t("installing") : t("install_file")}</button>
    <button disabled={disabled || pending} onClick={() => void perform(() => client.install(entry))}>{t("load_installed_module")}</button>

    {modules.map(module => <ModuleSettings key={module.id + module.installation_id + JSON.stringify(module.settings) + JSON.stringify(module.settings_status)} module={module} sharedGroups={sharedSettings} perform={perform} />)}
    {!modules.length && <p>{t("no_modules_installed")}</p>}
    </fieldset>
  </>
}
