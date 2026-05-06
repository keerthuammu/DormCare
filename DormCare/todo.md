📋 Recommended Next Steps (Priority Order)
✅ Priority 1 — Fix Bugs First [COMPLETED]
- Add apps to INSTALLED_APPS in settings.py [DONE]
- Fix TEMPLATES.DIRS to include BASE_DIR / 'templates' [DONE]
- Add LOGIN_URL and LOGIN_REDIRECT_URL to settings [DONE]
- Register AUTH_BACKENDS in settings if custom backend exists [DONE]
- Add flash message rendering to warden/base.html [DONE]
- Add capacity field to Hostel model (or remove from profile template) [DONE]
- Fix register_view to properly parse first and last name [DONE]
- Fix ValueError in registration by specifying backend [DONE]

✅ Priority 2 — Clean Up [COMPLETED]
- Delete templates/complaints/submit.html — dead orphan template [DONE]
- Fix duplicate imports in accounts/views.py [DONE]
- Fix TIME_ZONE in settings to 'Asia/Kolkata' [DONE]
- Modernize registration page with proper form fields [DONE]

🚀 Priority 3 — Future Features
- [ ] Implement Mess/Dining Menu system
- [ ] Implement Laundry booking system
- [ ] Implement Gate Pass system
- [ ] Implement Notifications/Announcements system
