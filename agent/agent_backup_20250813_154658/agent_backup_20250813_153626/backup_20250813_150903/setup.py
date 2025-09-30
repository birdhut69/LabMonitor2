from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="labmonitor-agent",
    version="1.0.0",
    author="Crait Studio",
    author_email="contact@crait.studio",
    description="A lightweight monitoring agent for lab environments",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/labmonitor-agent",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'psutil>=5.9.0',
        'requests>=2.28.1',
        'zeroconf>=0.39.0',
        'python-dotenv>=0.21.0',
        'pyautogui>=0.9.53',
        'pynput>=1.7.6',
        'cryptography>=38.0.0',
    ],
    python_requires='>=3.7',
    entry_points={
        'console_scripts': [
            'labmonitor=labmonitor.agent:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Education',
        'Intended Audience :: System Administrators',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Topic :: Education',
        'Topic :: System :: Monitoring',
        'Topic :: System :: Systems Administration',
    ],
)
