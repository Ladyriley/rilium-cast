from setuptools import setup

setup(
    name='rilium-cast', version='0.1.1',
    description='Offline original fictional cast profiles, continuity checks and casting books',
    python_requires='>=3.9', license='MIT', packages=['rilium_cast'],
    package_data={'rilium_cast':['ui.html','schemas/*.json','examples/*.json','examples/*.txt']},
    install_requires=[], entry_points={'console_scripts':['rilium-cast=rilium_cast.__main__:main']},
)
