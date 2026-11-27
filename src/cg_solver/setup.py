from setuptools import find_packages, setup

package_name = 'cg_solver'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='schmi',
    maintainer_email='guilherme.schmidt@sou.inteli.edu.br',
    description='Navegação (BFS) e mapeamento (DFS) do labirinto Culling Games',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'navegador = cg_solver.navegador:main',
            'mapeador = cg_solver.mapeador:main',
        ],
    },
)
