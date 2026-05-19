def get_profile_info_dict(profile):
	"""
	Returns a dictionary containing profile information.
	"""
	profile_info = {
		'profile_name': profile.name,
		'profile_img': profile.img.url if profile.img else "",
		'profile_phone_number': profile.phone_number, 
		'slug': profile.slug
	}
	return profile_info

