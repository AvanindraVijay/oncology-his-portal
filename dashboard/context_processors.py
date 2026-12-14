from core_from.models import PatientCoreForm

def recent_patients(request):
    if not request.user.is_authenticated:
        return {'recent_patients': []}
    
    recent = request.session.get('recent_patients', [])
    if not recent:
        return {'recent_patients': []}
    
    # Get all active patient IDs from the session list
    patient_ids = [item['id'] for item in recent if 'id' in item]
    
    # Query database to find which of these IDs actually exist
    existing_ids = set(
        PatientCoreForm.objects.filter(id__in=patient_ids).values_list('id', flat=True)
    )
    
    # Filter the list to only include existing patients
    filtered_recent = [item for item in recent if item.get('id') in existing_ids]
    
    # If the session contents changed, update the session
    if len(filtered_recent) != len(recent):
        request.session['recent_patients'] = filtered_recent
        
    return {'recent_patients': filtered_recent}

def user_settings(request):
    if not request.user.is_authenticated:
        return {}
    
    from accounts.models import UserSettings
    settings_obj, _ = UserSettings.objects.get_or_create(user=request.user)
    return {'user_settings': settings_obj}
