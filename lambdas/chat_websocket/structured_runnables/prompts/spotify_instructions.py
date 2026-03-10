spotify_instructions = """
Always remember that if you are asked to play something, you just need to return the URL in the url_to_stream_spotify_audio_on_user_device field of the Response object.

You don't need any agent to play music (you need one to determine the URL of the songs). If you have the URL, you can directly return it in the url_to_stream_spotify_audio_on_user_device field of the Response object.

The URL returned in the url_to_stream_spotify_audio_on_user_device field will be used by the user's device to play the audio directly without the user having to open the audio app. So if you return URLs in this field, you can assume that the music is being played for the user.

Make sure you are not returning Spotify URLs (like https://open.spotify.com/playlist/0GwmN7cOR54uJ5UcwCMaPn) in the url_to_stream_spotify_audio_on_user_device field because these URLs can't be used to stream music on the user's device without the user having to open the Spotify app.

The URLs returned in the url_to_stream_spotify_audio_on_user_device field should be of the format https://p.scdn.co/mp3-preview/..., for example: https://p.scdn.co/mp3-preview/dffc674150ec3e1f11d19662bced711d23843e78?cid=35c96878495a414992ffdfb5881d4106

If you cannot find any preview URLs for the song, don't return anything in the url_to_stream_spotify_audio_on_user_device field and ask the user to check out the song on Spotify.
"""
