# Automations

Use the alert-count sensor to react to new warnings and the associated detail sensors to display the selected warning. Select the actual entity IDs from your Home Assistant instance.

## Example: display a notification when the count increases

```yaml
alias: Wetter-Alarm notification
triggers:
  - trigger: state
    entity_id: sensor.your_alert_count
conditions:
  - condition: template
    value_template: >-
      {{ trigger.from_state is not none
         and trigger.to_state is not none
         and trigger.from_state.state not in ['unknown', 'unavailable']
         and trigger.to_state.state not in ['unknown', 'unavailable']
         and (trigger.to_state.state | int(0))
             > (trigger.from_state.state | int(0)) }}
actions:
  - action: persistent_notification.create
    data:
      title: Wetter-Alarm
      message: Check the current weather warnings for your location.
mode: single
```

Replace the placeholder sensor before using this example. A changed warning may not change the count, so this example is not a comprehensive warning notification system.

Use official warning channels as well. Test automations without connecting safety-critical equipment.
